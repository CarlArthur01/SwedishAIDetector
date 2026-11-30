# Examinatormöte – förberedelse (15 min)

## Upplägg
| Tid | Vad |
|---|---|
| 0–2 min | Pitch |
| 2–12 min | Frågor (viktigast först) |
| 12–15 min | Sammanfatta beslut, "missar jag något?" |

## Pitch (engelska, ~2 min) – i fyra delar

**1. Problem**
"I want to work on detecting AI-generated Swedish text. Detectors are mostly built and tested in English,
and usually on the same model they were trained on. In practice you never know which AI someone used."

**2. Gap**
"A Chalmers paper from June this year detected LLM text in Riksdag motions with a linear n-gram classifier.
But they trained only on Gemini output, and didn't test unseen generators, other genres or zero-shot
detectors. So we don't know if their detector would catch text from ChatGPT or Qwen."

**3. What I'll do**
"I build my own dataset: human texts from before 2022 – Riksdag speeches and Swedish Wikipedia – and for
each one, three open LLMs continue the first 50 words. So each human text has three AI versions with the
same topic and opening. Then I compare three kinds of detectors: TF-IDF with logistic regression, fine-tuned
KB-BERT, and two zero-shot methods I reimplement, Fast-DetectGPT and Binoculars."

**4. Main result**
"The core result is a matrix: train on one generator, test on the others, and the same across genres.
Plus analyses of text length, paraphrasing, important features, and manual error analysis. I evaluate with
AUROC and true positive rate at 1% false positives, with several seeds and bootstrap confidence intervals."

## Frågor

1. **A på Experimental Setup**
   "Would my own generated dataset plus reimplementing Fast-DetectGPT and Binoculars count as significant
   effort for an A? Or would you expect something more, like manual annotation?"
2. **Omfattning**
   "Is three generators and two genres a reasonable scope for 80 hours? If I need to cut, what should go first?"
3. **Generatorer**
   "Is it fine to use an API model like Gemini or GPT as one of the three generators?"
4. **Mänsklig data**
   "I only use human text from before 2022 to avoid AI contamination. Does that seem sound?"
5. **Generationsprotokoll**
   "I let models continue the first 50 words. The Chalmers paper instead summarised and rewrote texts.
   Is one more appropriate, or should I compare both?"
6. **Relaterat arbete** (om tid finns)
   "Is there related work I should know about, especially on Swedish or Scandinavian detection?"

## Om han frågar...
- **"Why does this matter?"** → Schools, newsrooms and the Riksdag want to detect AI text; a detector that
  only works on one model gives false confidence.
- **"What if everything is ~99%?"** → Then the cross-generator and length results are the story; in-domain
  near-perfect is expected (Chalmers got F1 0.97).
- **"What's your GPU plan?"** → Lab rooms + Colab/Kaggle; generation is batched, ~hours per model; zero-shot
  on a smaller model pair.
- **"Why reimplement instead of using their code?"** → Needed to adapt to Swedish models; I verify against
  official code on a small English sample.

## Svar från mötet
- Experimental setup:
- Omfattning:
- API-modell:
- Mänsklig data:
- Protokoll:
- Övrigt:
