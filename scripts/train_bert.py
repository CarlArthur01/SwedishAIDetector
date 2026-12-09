"""Fine-tune KB-BERT (Swedish BERT) as a detector, and explain it with Integrated Gradients.

Same experiments as train_classic.py:
  E1/E2: train on human texts + ONE generator, test on human texts + EACH generator
  E4:    test the same model on the other genre (same generator)
Riksdag is run with 5 seeds (BERT results vary between runs), abstracts with 1 seed.
The decision threshold is fixed on the dev split of the training data (5 % of human dev texts above it)
and used unchanged on every test set. Every text's score is also saved, so metrics can be recomputed
later without retraining.

Length curve: the same models (trained on full texts) are tested on texts cut to their first
25/50/100/200 words, with the dev threshold recomputed on dev texts cut to the same length.

Integrated Gradients (only for seed 0): for each test text, how much did each word push the
model towards "AI" (positive) or "human" (negative)? Averaged over all test texts it gives a
top list that can be compared with the Naive Bayes top lists.

Run on the lab computer (GPU) from the Projekt folder, with the course environment:
  source /courses/TDDE16/venv/bin/activate
  python3 scripts/train_bert.py            # original data  -> data/results/bert_results.csv (+ bert_scores.jsonl,
                                           #                   bert_length_results.csv)
  python3 scripts/train_bert.py masked     # masked data    -> data/results/bert_results_masked.csv
Attribution lists are written to data/results/bert_attributions[_masked].md
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import f1_score, roc_auc_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# Local copy on the LiU lab computers; otherwise downloaded from Hugging Face
LOCAL_MODEL = Path("/courses/TDDE16/models/KBLab/bert-base-swedish-cased")
MODEL = str(LOCAL_MODEL) if LOCAL_MODEL.exists() else "KBLab/bert-base-swedish-cased"
GENERATORS = ["gemini", "gemma", "mistral"]
SEEDS = {"riksdag": [0, 1, 2, 3, 4], "abstract": [0]}
MAX_TOKENS = 512        # BERT's limit; longer texts are cut at the end
EPOCHS = 3
BATCH_SIZE = 16
LEARNING_RATE = 2e-5
TARGET_FPR = 0.05       # share of human dev texts allowed above the threshold
LENGTHS = [25, 50, 100, 200]   # words kept from the start of each text in the length curve
IG_STEPS = 20           # steps from the "empty" text to the real text in Integrated Gradients
device = "cuda" if torch.cuda.is_available() else "cpu"
tokenizer = AutoTokenizer.from_pretrained(MODEL)


def subset(data, genre, split, generator):
    """Human texts + one generator's texts (1:1) from one genre and split."""
    return [r for r in data if r["genre"] == genre and r["split"] == split
            and r["generator"] in ("human", generator)]


def cut(rows, n_words):
    """Copies of the rows with each text cut to its first n_words words."""
    return [{**r, "text": " ".join(r["text"].split()[:n_words])} for r in rows]


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows({k: round(float(v), 4) if isinstance(v, (float, np.floating)) else v
                          for k, v in r.items()} for r in rows)


def encode(texts):
    return tokenizer(texts, truncation=True, max_length=MAX_TOKENS, padding=True, return_tensors="pt")


# ---------- Training and prediction ----------

def train(rows, seed):
    torch.manual_seed(seed)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, num_labels=2).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE)
    texts = [r["text"] for r in rows]
    labels = torch.tensor([int(r["label"] == "ai") for r in rows])
    rng = np.random.default_rng(seed)
    model.train()
    for epoch in range(EPOCHS):
        order = rng.permutation(len(texts))              # new random order every epoch
        for start in range(0, len(texts), BATCH_SIZE):
            idx = order[start:start + BATCH_SIZE]
            batch = encode([texts[i] for i in idx]).to(device)
            with torch.autocast(device, dtype=torch.bfloat16):   # faster on the GPU
                loss = model(**batch, labels=labels[idx].to(device)).loss
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()
        print(f"    epoch {epoch + 1}/{EPOCHS}, last loss {loss.item():.3f}")
    model.eval()
    return model


@torch.no_grad()
def predict(model, texts):
    """AI logit minus human logit for each text (> 0 means the model leans towards AI)."""
    scores = []
    for start in range(0, len(texts), 32):
        batch = encode(texts[start:start + 32]).to(device)
        with torch.autocast(device, dtype=torch.bfloat16):
            logits = model(**batch).logits.float()
        scores += (logits[:, 1] - logits[:, 0]).tolist()
    return np.array(scores)


def dev_threshold(model, dev):
    """Score that only TARGET_FPR of the human dev texts exceed."""
    human = [r["text"] for r in dev if r["label"] == "human"]
    return np.quantile(predict(model, human), 1 - TARGET_FPR)


def evaluate(model, test, threshold):
    """AUROC (no threshold needed) + what happens with the threshold fixed on the training dev split."""
    y = np.array([r["label"] == "ai" for r in test], dtype=int)
    scores = predict(model, [r["text"] for r in test])
    flagged = scores > threshold
    res = {"auroc": roc_auc_score(y, scores), "tpr": flagged[y == 1].mean(), "fpr": flagged[y == 0].mean(),
           "f1": f1_score(y, flagged), "n_test": len(y)}
    return res, scores


# ---------- Integrated Gradients ----------

def integrated_gradients(model, text):
    """Return (words, attribution per word). Positive = pushes towards AI."""
    enc = encode([text]).to(device)
    embed = model.get_input_embeddings()
    real = embed(enc["input_ids"])[0].detach()            # (tokens, hidden)
    baseline = torch.zeros_like(real)                     # the "empty" text
    alphas = torch.linspace(0, 1, IG_STEPS, device=device).view(-1, 1, 1)
    path = (baseline + alphas * (real - baseline)).requires_grad_(True)   # IG_STEPS interpolated texts
    mask = enc["attention_mask"].repeat(IG_STEPS, 1)
    ai_logit = model(inputs_embeds=path, attention_mask=mask).logits[:, 1]
    grads = torch.autograd.grad(ai_logit.sum(), path)[0]
    token_scores = ((real - baseline) * grads.mean(dim=0)).sum(dim=-1)    # one number per token

    # Join word pieces ("upp", "##sats") back into words and add their scores
    words, scores = [], []
    for token, score in zip(tokenizer.convert_ids_to_tokens(enc["input_ids"][0]), token_scores.tolist()):
        if token in tokenizer.all_special_tokens:
            continue
        if token.startswith("##") and words:
            words[-1] += token[2:]
            scores[-1] += score
        else:
            words.append(token)
            scores.append(score)
    return words, scores


def attribution_table(model, test, title, top_n=25, min_texts=5):
    """Average word attribution over all test texts -> markdown table."""
    total, n_texts = defaultdict(float), defaultdict(int)
    for r in test:
        words, scores = integrated_gradients(model, r["text"])
        seen = set()
        for w, s in zip(words, scores):
            total[w.lower()] += s
            if w.lower() not in seen:
                n_texts[w.lower()] += 1
                seen.add(w.lower())
    mean = {w: total[w] / n_texts[w] for w in total if n_texts[w] >= min_texts}
    ranked = sorted(mean, key=mean.get)
    lines = [f"\n## {title}\n", "| # | pushes towards AI | score | pushes towards human | score |",
             "|---|---|---|---|---|"]
    for i, (a, h) in enumerate(zip(ranked[::-1][:top_n], ranked[:top_n]), 1):
        lines.append(f"| {i} | {a} | {mean[a]:+.3f} | {h} | {mean[h]:+.3f} |")
    return lines


# ---------- Experiments ----------

def main():
    suffix = "_masked" if "masked" in sys.argv[1:] else ""
    data = [json.loads(line) for line in open(f"data/dataset{suffix}.jsonl", encoding="utf-8")]
    # The masked file only changes riksdag, so abstracts are only run on the original data
    genres = ["riksdag"] if suffix else ["riksdag", "abstract"]
    Path("data/results").mkdir(parents=True, exist_ok=True)
    results_path = f"data/results/bert_results{suffix}.csv"
    length_path = f"data/results/bert_length_results{suffix}.csv"
    attributions_path = f"data/results/bert_attributions{suffix}.md"
    attribution_lines = ["# Integrated Gradients, KB-BERT (seed 0, test split)\n",
                         "score = mean attribution per occurrence; word must appear in at least 5 test texts."]

    results, length_results = [], []
    scores_file = open(f"data/results/bert_scores{suffix}.jsonl", "w", encoding="utf-8")
    for genre in genres:
        other = "abstract" if genre == "riksdag" else "riksdag"
        for train_gen in GENERATORS:
            for seed in SEEDS[genre]:
                print(f"{genre} / {train_gen} / seed {seed}")
                model = train(subset(data, genre, "train", train_gen), seed)
                dev = subset(data, genre, "dev", train_gen)
                threshold = dev_threshold(model, dev)
                tests = [("E1" if g == train_gen else "E2", genre, g) for g in GENERATORS]
                tests.append(("E4", other, train_gen))
                for experiment, test_genre, test_gen in tests:
                    test = subset(data, test_genre, "test", test_gen)
                    res, scores = evaluate(model, test, threshold)
                    results.append({"experiment": experiment, "detector": "bert", "seed": seed,
                                    "train_genre": genre, "test_genre": test_genre,
                                    "train_gen": train_gen, "test_gen": test_gen, "threshold": threshold, **res})
                    for r, sc in zip(test, scores):
                        scores_file.write(json.dumps({"seed": seed, "train_genre": genre, "train_gen": train_gen,
                                                      "threshold": round(float(threshold), 4),
                                                      "text_id": r["text_id"], "label": r["label"],
                                                      "score": round(float(sc), 4)}) + "\n")
                    print(f"    {experiment} test {test_genre}/{test_gen}: AUROC {res['auroc']:.3f}, "
                          f"TPR {res['tpr']:.2f}, FPR {res['fpr']:.2f}")
                # Length curve (same genre, all generators)
                for n_words in LENGTHS:
                    threshold_n = dev_threshold(model, cut(dev, n_words))
                    for test_gen in GENERATORS:
                        res, _ = evaluate(model, cut(subset(data, genre, "test", test_gen), n_words), threshold_n)
                        length_results.append({"detector": "bert", "seed": seed, "genre": genre,
                                               "train_gen": train_gen, "test_gen": test_gen, "n_words": n_words,
                                               "threshold": threshold_n, **res})
                    print(f"    {n_words} words: AUROC " + ", ".join(
                        f"{r['test_gen']} {r['auroc']:.3f}" for r in length_results[-len(GENERATORS):]))
                if seed == 0:
                    attribution_lines += attribution_table(model, subset(data, genre, "test", train_gen),
                                                           f"{genre} – human vs {train_gen}")
                    Path(attributions_path).write_text("\n".join(attribution_lines) + "\n", encoding="utf-8")
                del model
                torch.cuda.empty_cache()
                # Save after every model, so a crash does not lose finished runs
                write_csv(results_path, results)
                write_csv(length_path, length_results)
                scores_file.flush()

    scores_file.close()
    print(f"Wrote {results_path}, {length_path} and {attributions_path}")


if __name__ == "__main__":
    main()
