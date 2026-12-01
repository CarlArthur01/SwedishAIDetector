"""Generera en AI-text per mänsklig källtext.

Flöde: läs källtexter -> bygg prompt från metadata -> låt modellen skriva -> spara en rad per text i
data/generated/<genre>_<modell>.jsonl. Texter som redan finns i filen hoppas över, så skriptet kan
avbrytas och köras igen (t.ex. när Geminis dagskvot är slut).

  python3 scripts/generate.py --model gemini --genre all --sample 20   # stickprov
  python3 scripts/generate.py --model gemini --genre all               # allt
  python3 scripts/generate.py --model gemma --genre riksdag --dry-run  # visa prompter
"""
import argparse, datetime, json, os, random, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config" / "generation.json").read_text(encoding="utf-8"))
HUMAN = {"riksdag": ROOT / "data" / "human_riksdag.jsonl", "abstract": ROOT / "data" / "human_diva.jsonl"}


def target_words(row):
    """Begärd längd = mänsklig längd × length_factor, avrundad till 10 ord (modellerna skriver annars kortare)."""
    return round(row["n_words"] * CFG["decoding"]["length_factor"] / 10) * 10


def build_prompt(genre, row):
    """Fyll i promptmallen för genren med källtextens metadata."""
    if genre == "riksdag":
        return CFG["prompts"]["riksdag"].format(
            parti_namn=CFG["parti_namn"][row["parti"]], amne=row["amne"], n_words=target_words(row))
    return CFG["prompts"]["abstract"].format(
        titel=row["titel"], nyckelord=", ".join(row["nyckelord"]), n_words=target_words(row))


# --- Två sätt att anropa en modell. Båda returnerar (generate, info), där generate tar en LISTA med
#     prompter och returnerar en lista med texter. API:t tar en i taget, den lokala modellen en hel batch. ---

def api_model(m):
    """Modell via ett OpenAI-kompatibelt API (här Geminis gratisnivå). En prompt per anrop."""
    from openai import OpenAI
    client = OpenAI(base_url=m["base_url"], api_key=os.environ[m["api_key_env"]])
    pause = 60 / m["requests_per_minute"]                     # håll oss under minutgränsen

    def generate_one(prompt, max_tokens):
        for attempt in range(5):
            try:
                time.sleep(pause)
                r = client.chat.completions.create(
                    model=m["model_id"], messages=[{"role": "user", "content": prompt}], max_tokens=max_tokens,
                    temperature=CFG["decoding"]["temperature"], top_p=CFG["decoding"]["top_p"])
                return r.choices[0].message.content.strip()
            except Exception as e:
                quota = "RateLimit" in e.__class__.__name__ or "429" in str(e)
                if quota and attempt >= 1:                     # kvotfel två gånger i rad -> dagskvoten är slut
                    sys.exit("Kvoten är slut (troligen dagskvoten, nollställs kl. 09.00 svensk tid). "
                             "Kör samma kommando igen då – skriptet fortsätter där det slutade.")
                print(f"  fel ({e.__class__.__name__}), försöker igen om 60 s")
                time.sleep(60)                                 # en minutgräns hinner nollställas
        sys.exit("För många fel i rad – avbryter.")

    def generate(prompts, max_tokens):
        return [generate_one(p, max_tokens) for p in prompts]
    return generate, {"model_id": m["model_id"], "api": m["base_url"]}


def local_model(m):
    """Hugging Face-modell lokalt på GPU, 4-bit-kvantiserad – samma upplägg som i Lab 5."""
    import torch, transformers
    model_id = m["model_id"] if Path(m["model_id"]).exists() or not m["model_id"].startswith("/") else m["fallback_model_id"]
    quant = transformers.BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                            bnb_4bit_compute_dtype=torch.bfloat16)
    loader = transformers.AutoProcessor if m["use_processor"] else transformers.AutoTokenizer
    proc = loader.from_pretrained(model_id)
    model = getattr(transformers, m["auto_class"]).from_pretrained(
        model_id, quantization_config=None if model_id.endswith("bnb-nf4") else quant,
        dtype=torch.bfloat16, device_map="auto")
    tok = proc if not m["use_processor"] else getattr(proc, "tokenizer", proc)  # processorer har en tokenizer inuti
    tok.padding_side = "left"                                  # vid batchning: fyll ut till vänster, så alla
    tok.pad_token = tok.pad_token or tok.eos_token             # texter slutar där genereringen ska börja

    def generate(prompts, max_tokens):
        if m.get("tokenize_in_template"):                      # t.ex. Mistral (tekken.json): mallen måste tokenisera
            inputs = tok.apply_chat_template(                  # själv, annars blir [INST] vanlig text
                [[{"role": "user", "content": p}] for p in prompts], add_generation_prompt=True, tokenize=True,
                padding=True, return_tensors="pt", return_dict=True, **m.get("chat_template_kwargs", {})
            ).to(model.device)
        else:
            chats = [proc.apply_chat_template([{"role": "user", "content": p}], add_generation_prompt=True,
                                              tokenize=False, **m.get("chat_template_kwargs", {})) for p in prompts]
            inputs = tok(chats, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        with torch.inference_mode():
            out = model.generate(**inputs, max_new_tokens=max_tokens, do_sample=True, pad_token_id=tok.pad_token_id,
                                 temperature=CFG["decoding"]["temperature"], top_p=CFG["decoding"]["top_p"])
        new_tokens = out[:, inputs["input_ids"].shape[1]:]     # bara det modellen skrev, inte prompten
        return [tok.decode(t, skip_special_tokens=True).strip() for t in new_tokens]
    return generate, {"model_id": model_id, "gpu": torch.cuda.get_device_name(0), "quantization": "4-bit nf4"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=list(CFG["models"]))
    ap.add_argument("--genre", default="all", choices=["riksdag", "abstract", "all"])
    ap.add_argument("--sample", type=int, default=0, help="bara N slumpade källtexter per genre")
    ap.add_argument("--dry-run", action="store_true", help="visa tre prompter, generera inget")
    args = ap.parse_args()

    for line in (ROOT / ".env").read_text().splitlines() if (ROOT / ".env").exists() else []:
        if "=" in line:                                         # läs API-nyckeln från .env
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())

    genres = ["riksdag", "abstract"] if args.genre == "all" else [args.genre]
    sources = {g: [json.loads(l) for l in open(HUMAN[g], encoding="utf-8")] for g in genres}
    if args.sample:
        sources = {g: random.Random(42).sample(rows, args.sample) for g, rows in sources.items()}

    if args.dry_run:
        for g, rows in sources.items():
            for row in rows[:3]:
                print(f"[{g} {row['source_id']}, {row['n_words']} ord]\n{build_prompt(g, row)}\n")
        return

    m = CFG["models"][args.model]
    generate, info = api_model(m) if m["backend"] == "openai_compat" else local_model(m)

    out_dir = ROOT / "data" / "generated" / ("sample" if args.sample else "")
    out_dir.mkdir(parents=True, exist_ok=True)
    for g, rows in sources.items():
        path = out_dir / f"{g}_{args.model}.jsonl"
        done = {json.loads(l)["source_id"] for l in open(path, encoding="utf-8")} if path.exists() else set()
        todo = [row for row in rows if row["source_id"] not in done]
        todo.sort(key=target_words)                            # lika långa texter i samma batch -> mindre utfyllnad
        batch_size = m.get("batch_size", 1)
        print(f"{g}: {len(done)} klara, {len(todo)} kvar (batch {batch_size})")
        for start in range(0, len(todo), batch_size):
            batch = todo[start:start + batch_size]
            prompts = [build_prompt(g, row) for row in batch]
            max_tokens = int(max(map(target_words, batch)) * CFG["decoding"]["max_new_tokens_per_word"]
                             + CFG["decoding"]["max_new_tokens_extra"])
            t0 = time.time()
            texts = generate(prompts, max_tokens)
            with open(path, "a", encoding="utf-8") as f:       # spara direkt -> inget går förlorat vid avbrott
                for row, prompt, text in zip(batch, prompts, texts):
                    record = {"text_id": f"{row['source_id']}-{args.model}", "source_id": row["source_id"],
                              "genre": g, "label": "ai", "generator": args.model, "prompt": prompt,
                              "raw_output": text, "n_words_raw": len(text.split()), "target_words": target_words(row),
                              "human_words": row["n_words"], "decoding": CFG["decoding"], "model": info,
                              "generated_at": datetime.datetime.now().isoformat(timespec="seconds")}
                    f.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(f"  {start + len(batch)}/{len(todo)}  ({time.time() - t0:.0f} s för {len(batch)} texter)")
        print()


if __name__ == "__main__":
    main()
