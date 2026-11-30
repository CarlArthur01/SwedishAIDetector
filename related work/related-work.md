# Related work – AI-genererad svensk text (TDDE16-projektet)

Samlade 2026-11-27. Nästan allt nedan ligger **öppet** (arXiv, ACL Anthology, studentuppsatser), så du
behöver bara skolans nätverk för enstaka förlagssidor. Varje post har en kort sammanfattning och
varför den är relevant. Läsordning: ★★★ läs noga, ★★ läs metod och resultat, ★ skumma.

---

## 1. Svenska arbeten (närmast projektet)

### ★★★ Suvanto m.fl. (2026) – Detecting undisclosed LLM-generated content in parliamentary texts
- arXiv:2606.14209 – https://arxiv.org/abs/2606.14209
- Brittiska och svenska parlamentstexter (Riksdagsmotioner). Tränar en tolkningsbar (glass-box) linjär
  n-gram-klassificerare på texter från före LLM-eran och LLM-genererade versioner av dem.
  Klassificeraren tränades bara på Gemini-text. Fann AI-innehåll i ca 6 % av motionerna 2025–2026.
- **Relevans:** närmast oss. Saknar generalisering till nya generatorer och genrer. Deras glass-box-modell
  liknar vår TF-IDF/LR, och deras viktigaste n-gram kan jämföras med vår attribution.
- Kontrollera: fullständig författarlista, vilka Gemini-versioner, hur de genererade texterna (prompter).

### ★★★ Welsh (2026) – LLM-generated Swedish: Linguistic Features, Detection, and Human Judgement
- Masteruppsats, Institutionen för lingvistik och filologi, Uppsala universitet. PDF: `FULLTEXT01.pdf` i denna mapp.
- **RQ:** (1) ytskillnader human vs LLM-svenska, (2) hur promptdesign (två "evasive" prompter) påverkar
  detekterbarhet, (3) människor vs AI-detektorer.
- **Data:** 170 kandidatuppsatsabstracts (DiVA, före 2017) + 1 149 forumkommentarer (Reddit, Flashback,
  före 2017). Genererat från titel+nyckelord resp. trådfråga. Huvudgenerator **GPT-5.2** (5 276 texter);
  mindre set med **GPT-5.6** och **Mistral Small 3.2** (100 dokument per klass). Temp 1.0.
- **Feature-analys:** 21–30 lingvistiska mått (syntaktisk komplexitet, lexikal variation, läsbarhet,
  pragmatiska markörer, interpunktion, NER, sentiment, perplexitet/burstiness), parat Wilcoxon + FDR.
  LLM-svenska är längre, har fler meningar, annan interpunktion, färre namngivna entiteter, mer neutral ton.
- **Detektion:** (a) logistisk regression på flerspråkiga sentence embeddings (mpnet), 5-fold CV,
  **grupperad per källa** (StratifiedGroupKFold) – AUC ca 0,80–0,97, GPT-5.6 informellt nära slump;
  (b) LLM-as-judge (Claude, Gemini, DeepSeek-R1) med kodade motiveringar.
- **"Generalisation across generators"** = separerbarhet mätt *per generator* med CV – **inte** träna på en
  generator och testa på en annan.
- Egen begränsning: feature-analysen bara på en generator; framtida arbete: fler genrer (t.ex. nyheter),
  fler och **öppna** modeller.
- **Relevans för oss:** se `welsh-vs-oss.md`.

### ★ Hintze (2026) – (citerad i Welsh) LLM-as-judge på 17 007 svenska uppsatser i DiVA 2020–2025
- Fann signifikanta språkliga skiften efter nov 2022. Stöder att mänsklig text bör vara från före 2022.
- Hämta fullständig referens ur Welshs bibliografi.

### ★★ Landberg (2024) – AI-Wolf in Sheep's Clothing: Distinguishing between Swedish humans and AI wannabes
- Masteruppsats, Chalmers – https://odr.chalmers.se/items/916af05a-e9e5-4718-96c4-f6a51215b722
- Testar färdiga AI-detektorer och chatbotar på 400 mänskliga + 400 AI-texter per språk (svenska, engelska).
  Mänsklig text klassades alltid rätt; svensk AI-text upptäcktes ungefär 9 av 10 gånger.
- **Relevans:** svensk bakgrund. Färdiga verktyg, inga egna detektorer, ingen generaliseringsanalys.
- Kontrollera: vilka verktyg och vilken LLM som användes.

## 2. Flerspråkiga benchmarkar och generalisering

### ★★★ Wang m.fl. (2024) – M4: Multi-generator, Multi-domain, and Multi-lingual Black-Box Machine-Generated Text Detection
- EACL 2024 – https://aclanthology.org/2024.eacl-long.83/ · data: https://github.com/mbzuai-nlp/M4
- 7 språk (arabiska, bulgariska, kinesiska, engelska, indonesiska, ryska, urdu), 6 generatorer.
  Detektorer generaliserar dåligt till nya domäner och generatorer, och klassar då AI-text som mänsklig.
- **Relevans:** förebild för vår generaliseringsdesign (samma generator/ny domän, samma domän/ny generator).
  Ingen svenska.

### ★★ Macko m.fl. (2023) – MULTITuDE: Large-Scale Multilingual Machine-Generated Text Detection Benchmark
- EMNLP 2023 – https://aclanthology.org/2023.emnlp-main.616/
- 74 081 texter, 11 språk, 8 flerspråkiga LLM:er. Jämför zero-shot och finjusterade detektorer, och
  generalisering till nya språk och LLM:er.
- **Relevans:** visar generaliseringsproblemet över språk och generatorer. Ingen svenska.

### ★★ Dugan m.fl. (2024) – RAID: A Shared Benchmark for Robust Evaluation of Machine-Generated Text Detectors
- ACL 2024 – https://arxiv.org/abs/2405.07940
- Stor engelsk benchmark: många generatorer, avkodningsstrategier, domäner och attacker (t.ex. parafrasering).
- **Relevans:** stöd för robusthetsanalyser (textlängd, avkodning).

## 3. Zero-shot-detektion (valfri del)

### ★★ Mitchell m.fl. (2023) – DetectGPT: Zero-Shot Machine-Generated Text Detection using Probability Curvature
- ICML 2023 – https://arxiv.org/abs/2301.11305
- Grundidén: AI-text ligger nära ett lokalt maximum av modellens log-sannolikhet.

### ★ Bao m.fl. (2024) – Fast-DetectGPT
- ICLR 2024 – https://arxiv.org/abs/2310.05130
- Snabbare variant av DetectGPT via villkorad sannolikhetskurvatur.

### ★ Hans m.fl. (2024) – Spotting LLMs With Binoculars: Zero-Shot Detection of Machine-Generated Text
- ICML 2024 – https://arxiv.org/abs/2401.12070 · kod: https://github.com/ahans30/Binoculars
- Observer + performer-modell med samma tokenizer (original: Falcon-7B och Falcon-7B-Instruct).

## 4. Bias och falska positiva

### ★★ Liang m.fl. (2023) – GPT detectors are biased against non-native English writers
- Patterns (2023) – https://arxiv.org/abs/2304.02819
- Detektorer flaggar texter av icke-modersmålstalare som AI-genererade.
- **Relevans:** motiverar analysen av vilka mänskliga texter som flaggas felaktigt, och TPR vid 1 % FPR.

## 5. Feature attribution (för RQ4)

### ★★★ Sundararajan m.fl. (2017) – Axiomatic Attribution for Deep Networks (Integrated Gradients)
- ICML 2017 – https://arxiv.org/abs/1703.01365
- Attribution på tokennivå för BERT. Implementeras i Captum.

### ★★ Lundberg & Lee (2017) – A Unified Approach to Interpreting Model Predictions (SHAP)
- NeurIPS 2017 – https://arxiv.org/abs/1705.07874
- Alternativ till Integrated Gradients; `shap`-paketet stöder Hugging Face-modeller.

### ★ Ribeiro m.fl. (2016) – "Why Should I Trust You?" Explaining the Predictions of Any Classifier (LIME)
- KDD 2016 – https://arxiv.org/abs/1602.04938
- Modellagnostisk lokal förklaring. Bra som jämförelse eller bakgrund.

### ★ Kokhlikyan m.fl. (2020) – Captum: A unified and generic model interpretability library for PyTorch
- https://arxiv.org/abs/2009.07896 · https://captum.ai
- Verktyget för Integrated Gradients på KB-BERT.

> Tips: sök också efter arbeten om **faithfulness** av förklaringar (t.ex. "ERASER benchmark",
> DeYoung m.fl. 2020, ACL) – det stöder testet där vi tar bort de viktigaste dragen och mäter prestandafallet.

## 6. Modeller och resurser

### ★ Malmsten m.fl. (2020) – Playing with Words at the National Library of Sweden – Making a Swedish BERT (KB-BERT)
- https://arxiv.org/abs/2007.01658
- Den svenska BERT-modellen vi finjusterar (samma som i Lab 2).

### ★ Ekgren m.fl. (2024) – GPT-SW3: An Autoregressive Language Model for the Nordic Languages
- LREC-COLING 2024 – https://aclanthology.org/2024.lrec-main.695/ · modeller: https://huggingface.co/AI-Sweden-Models
- Svensk poängmodell för den valfria zero-shot-delen (bas + instruct med samma tokenizer).

### ★★ Gemma Team (2026) – Gemma 4 Technical Report (motivering för generatorvalet)
- arXiv:2607.02770 – https://arxiv.org/abs/2607.02770 · modellkort: https://ai.google.dev/gemma/docs/core/model_card_4
- Öppna vikter (Apache 2.0), storlekar E2B, E4B, 12B, 26B A4B, 31B; förtränad på 140+ språk, "out-of-the-box"
  stöd för 35+ språk; både förtränade och instruktionstränade varianter.
- Svenska: på EuroEval rankas **Gemma 4 31B** som bästa öppna modell på svenska, norska, danska och finska;
  på svenska plats 3 totalt (poäng 1,22), plats 1 bland öppna modeller.
  - **Primärkälla att citera:** EuroEval-topplistan, https://euroeval.com/leaderboards/ (ange åtkomstdatum),
    och benchmarkens artikel: Nielsen m.fl. (2024), *Encoder vs Decoder: Comparative Analysis of Encoder and
    Decoder Language Models on Multilingual NLU Tasks*, https://arxiv.org/abs/2406.13469 (ScandEval/EuroEval).
  - Sekundär sammanfattning: Berget AI, https://berget.ai/en/blog/gemma-4-general-availability
    (obs: adressen utan `/en/` ger 404).
  - Rankningen gäller 31B – kontrollera 12B på topplistan innan det används som argument för 12B.
- **Relevans:** motivering för att ha med Gemma 4 som öppen generator (aktuell, stark på nordiska språk,
  samma modell som i Lab 5).

### ★ EuroLLM-9B: Technical Report (2025)
- https://arxiv.org/abs/2506.04079
- Kandidat som generator: öppen europeisk modell som stöder svenska.

---

## Att göra
- [ ] Läs Suvanto m.fl. och Welsh noga (★★★) – notera prompter, generatorer och vilka drag de hittar.
- [x] Kolla i Welsh om generalisering över generatorer testades – nej, bara separat per generator (se `welsh-vs-oss.md`).
- [ ] Sök efter fler svenska/nordiska arbeten (DiVA, ACL Anthology: "Swedish" + "machine-generated text").
- [ ] Lägg in BibTeX för allt ovan i `custom.bib` i Overleaf (hämta från ACL Anthology / arXiv / DiVA).

## Föreslagen gapformulering
Se avsnitt 5 i `welsh-vs-oss.md` (uppdaterad efter att Welsh lästs).
