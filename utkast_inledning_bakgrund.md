# Utkast: Introduction + Background (engelska)

*Utkast 2026-11-29. Målomfång: Introduction ≈ 0,75 sida (~450 ord), Background ≈ 0,5 sida (~300 ord).*
*`[VERIFY]` = kontrollera mot källan innan inlämning. `[RESULT]` = fylls i när experimenten är klara.*
*Introduktionens bidragslista bör skrivas om sist, så att den matchar resultaten.*

---

## 1 Introduction

Large language models (LLMs) now write fluent text in many languages besides English, and their output is
already showing up in Swedish public institutions. Suvanto et al. (2026) find a steadily growing,
undisclosed use of LLMs in parliamentary texts: by 2026, over 9% of Swedish Riksdag motions contain at least
one paragraph identified as AI-generated. Reliable detection of machine-generated text (MGT) in Swedish is therefore a
practical concern, not only a research question.

Research on English and other major languages shows a consistent pattern. A supervised detector does very
well on text from the generators it was trained on, but its performance drops sharply on generators it has
not seen (Wang et al., 2024a; Dugan et al., 2024; Wu et al., 2024). Generators also tend to form families:
in MULTITuDE, detectors transfer between models from the same developer but poorly, or even negatively,
across families (Macko et al., 2023). A detector that is only evaluated on one generator therefore says
little about how it will behave on another.

For Swedish this question has not been studied. None of the large MGT benchmarks or shared tasks include
Swedish; the only Nordic data we know of is the Norwegian test set of the COLING 2025 shared task (Wang et
al., 2025). The two Swedish detection studies each build their data mainly from one generator: Gemini for
parliamentary motions (Suvanto et al., 2026) and GPT-5.2 for thesis abstracts (Welsh, 2026), and neither
explains *which* textual features make a detector fail on a new generator. Moreover, Suvanto et al.
rejected the open models they tried (Gemma 3 and Llama 3.1) because their Swedish output was poor, leaving
open-weight generators untested for Swedish.

We address this gap with a controlled cross-generator study of Swedish MGT detection in two genres,
parliamentary speeches and student thesis abstracts. For every human text, written before the release of
ChatGPT, we generate a counterpart with each of three instruction-tuned models: the open-weight Gemma 4 and
Mistral Small 3.2, and the closed Gemini 3.5 Flash-Lite. Gemma 4 and Gemini come from the same developer and
research lineage, which lets us ask whether related open and closed models share detectable features,
while Mistral provides an independent model family. We train three detectors of increasing complexity
(Naive Bayes, TF-IDF with logistic regression, and a fine-tuned Swedish BERT) on each generator and test
them on all three, and we use feature attribution to explain the resulting pattern.

We ask:
**RQ1** How well can AI-generated Swedish be separated from human text when the detector is tested on the
generator it was trained on?
**RQ2** How much does detection degrade on an unseen generator?
**RQ3** Which textual features do the detectors rely on, do they differ between generators, and do they
explain the results of RQ2?
**RQ4** How much does detection degrade across genres, and are the most important features genre-bound or
genre-independent?

Our contributions are:
(1) a Swedish MGT dataset of 996 human texts and 2,988 generated texts from three generators in two
genres, released under licenses that allow redistribution `[VERIFY: Riksdag/DiVA terms + model licenses]`;
(2) a cross-generator evaluation for Swedish, `[RESULT: one-sentence headline, e.g. "showing that AUROC
drops from X on seen to Y on unseen generators"]`; and
(3) an attribution analysis that links the drop to generator-specific features `[RESULT]`.

*(~480 ord)*

---

## 2 Background

**Cross-generator generalisation.** Multi-generator benchmarks such as M4 (Wang et al., 2024a), RAID (Dugan
et al., 2024) and DetectRL (Wu et al., 2024) agree that detectors which are near-perfect in-domain degrade
on unseen generators and domains. RAID also includes open-weight models (Mistral 7B, MPT, Llama 2) precisely
to vary the open/closed dimension. Open models from the Mistral family have since become standard
generators in benchmarks and shared tasks (Macko et al., 2025; Bevendorff et al., 2024), and Gemma models
appear in newer ones (La Cava and Tagarelli, 2025; Wang et al., 2025).

**Detection beyond English.** In multilingual settings, fine-tuned encoders such as XLM-R and mDeBERTa
outperform zero-shot statistical methods, and detectors trained on English transfer poorly to other
languages (Macko et al., 2023, 2025). Zero-shot detectors also depend on how well their scoring model
handles the language: Binoculars has low recall on non-English text (Hans et al., 2024). For Swedish,
Suvanto et al. (2026) detect Gemini-generated Riksdag motions with an interpretable n-gram classifier
(F1 = 0.97), and Welsh (2026) studies Swedish thesis abstracts with embedding classifiers and human judges,
who performed at chance level `[VERIFY: 52.6 %]`. Commercial detectors have been found to perform worse on
Swedish than on English text (Landberg, 2024). We complement this work with several generators, a
language-specific encoder (KB-BERT; Malmsten et al., 2020) and an explicit analysis of the features
behind cross-generator failures.

**Explaining detectors.** To explain the classifiers' decisions we use model-intrinsic weights for the
linear models and Integrated Gradients (Sundararajan et al., 2017) for BERT, and we test how faithful the
explanations are by removing the most important features.

*(~300 ord)*

---

## Källor som citeras i utkastet

| Kortform | Källa |
|---|---|
| Bevendorff et al., 2024 | Overview of the "Voight-Kampff" Generative AI Authorship Verification Task at PAN 2024, CLEF 2024 Working Notes, CEUR Vol-3740 |
| Dugan et al., 2024 | RAID: A Shared Benchmark for Robust Evaluation of Machine-Generated Text Detectors, ACL 2024, arXiv:2405.07940 |
| Hans et al., 2024 | Spotting LLMs with Binoculars, ICML 2024, arXiv:2401.12070 |
| La Cava and Tagarelli, 2025 | OpenTuringBench, EMNLP 2025, arXiv:2504.11369 |
| Landberg, 2024 | AI-Wolf in Sheep's Clothing, MSc thesis, Chalmers (odr.chalmers.se) |
| Macko et al., 2023 | MULTITuDE, EMNLP 2023, arXiv:2310.13606 |
| Macko et al., 2025 | MultiSocial, ACL 2025, arXiv:2406.12549 |
| Malmsten et al., 2020 | Playing with Words at the National Library of Sweden – Making a Swedish BERT, arXiv:2007.01658 |
| Sundararajan et al., 2017 | Axiomatic Attribution for Deep Networks, ICML 2017 |
| Suvanto et al., 2026 | Detecting undisclosed LLM-generated content in parliamentary texts, arXiv:2606.14209 |
| Wang et al., 2024a | M4, EACL 2024 |
| Wang et al., 2025 | GenAI Content Detection Task 1, COLING 2025 workshop, arXiv:2501.11012 |
| Welsh, 2026 | LLM-generated Swedish: Linguistic Features, Detection, and Human Judgement, Uppsala University `[VERIFY: år, nivå, DiVA-länk; annars GitHub ginawelsh/masters_thesis]` |
| Wu et al., 2024 | DetectRL, NeurIPS 2024 Datasets & Benchmarks, arXiv:2410.23746 |

## Att göra innan inlämning

- [x] Suvantos siffra: >9 % av svenska motioner 2026 har minst ett AI-genererat stycke (från abstractet).
- [ ] Welsh: år, nivå och om GPT-5.2 är huvudgenerator. Siffran 52,6 % för mänskliga bedömare.
- [ ] Landberg: att svenska upptäcktes sämre än engelska (ev. med siffror).
- [ ] Licens för att dela datasetet: Riksdagens och DiVA:s villkor, Gemma 4 och Mistral (Apache 2.0) och Gemini API-villkor.
- [ ] Om referenserna räknas in i de 6 sidorna: stryk La Cava & Tagarelli och Bevendorff först.
- [ ] Om zero-shot (GPT-SW3) körs: lägg till en mening i Background om scoringmodeller (Bao et al., 2024; Hans et al., 2024).
