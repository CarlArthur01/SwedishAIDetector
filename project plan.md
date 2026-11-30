# Projektplan – Upptäckt av AI-genererad svensk text

TDDE16 Text Mining, individuellt projekt. Mål: betyg 5 (5× A, eller 4× A + 2× C).
Rapport: ACL-mall, 6 sidor. **Mål: klart 20 december 2026.**

> **Version 3.3, 2026-11-27.** 500 källtexter per genre; generatorer Gemma 4 + Mistral Small (lokalt) och
> Gemini 3.5 Flash-Lite (gratis-API); ingen kostnad. Alla projektfiler ligger i `TDDE16/Projekt/`.
> Tidigare version 3.1: Huvudfråga: generalisering över generatorer + en djup analys (feature
> attribution). Genreskiftet (riksdagsanföranden ↔ uppsatsabstracts) är ett mindre, kompletterande resultat
> (RQ4). Allt annat ligger i avsnitt 12, "Extra arbete om tid finns över".

---

## 0. Feedback från examinatorn (2026-11-26)

| Examinatorns kommentar | Hur planen tar hand om det |
|---|---|
| Feature attribution ger högre betyg | Egen forskningsfråga (RQ3) och projektets huvudanalys (avsnitt 7) |
| Använd en instruktionstränad LLM, prompta med instruktion om vilken text du vill ha, modellerad på det mänskliga datasetet | Instruktionsprompter byggda från varje anförandes metadata (parti, debattämne, längd) (avsnitt 4.2) |
| Naive Bayes kan vara kul att testa | Naive Bayes på token counts, som i Lab 2 |
| Finjustera en svensk BERT | KB-BERT |
| Lägg tiden på analysen och på att förstå *varför*; att få bästa klassificeraren är jättesvårt | Få detektorer och en genre, så att tiden går till analys |

## 1. Kort sammanfattning

Vi bygger ett svenskt dataset i två genrer – riksdagsanföranden (talad politisk text) och uppsatsabstracts
(skriven akademisk text), båda från före ChatGPT – med AI-genererade motsvarigheter från tre
instruktionstränade LLM:er. Vi tränar tre detektorer (Naive Bayes, TF-IDF + logistisk regression,
finjusterad KB-BERT), testar **om de fungerar på generatorer de inte tränats på** (huvudfrågan) och **på en
annan genre** (kompletterande), och använder **feature attribution** för att förklara *varför* de lyckas
eller misslyckas.

## 2. Forskningsfrågor

- **RQ1 (sedd generator):** Hur väl kan AI-genererad svensk text skiljas från mänsklig när detektorn testas
  på samma generator som den tränats på?
- **RQ2 (ny generator):** Hur mycket försämras detektionen när texten kommer från en LLM som detektorn inte
  sett under träning?
- **RQ3 (förklaring):** Vilka drag i texten bygger detektorerna sina beslut på, skiljer de sig mellan
  generatorer, och förklarar de resultaten i RQ2?
- **RQ4 (ny genre, kompletterande):** Hur mycket försämras detektionen när detektorn tränas på en genre och
  testas på den andra, och är de viktigaste dragen genrebundna (ämnesord) eller genreöverskridande (stildrag)?

**Hypotes:** Detektorerna är nästan perfekta på en sedd generator (jfr F1 ≈ 0,97 hos Suvanto m.fl. 2026),
men tappar tydligt på nya generatorer, eftersom de lär sig **generatorspecifika** drag (typiska fraser och
ordval för en viss LLM) snarare än generella AI-drag. Genreskiftet ger ett ännu större fall, eftersom en del
av de inlärda dragen är genrebundna; Welsh (2026) fann att AI-signalerna skiftar mellan register.

## 3. Bakgrund och forskningslucka

| Arbete | Vad de gjorde | Relevans |
|---|---|---|
| Wang m.fl. 2024 (EACL) – M4 | 7 språk, 6 generatorer; detektorer generaliserar dåligt till nya domäner och generatorer | Förebild för generaliseringsdesignen – **ingen svenska** |
| Macko m.fl. 2023 (EMNLP) – MULTITuDE | 11 språk, 8 LLM:er, zero-shot vs finjusterade | **Ingen svenska** |
| **Suvanto m.fl. 2026 (arXiv 2606.14209)** | Riksdagsmotioner, tolkningsbar linjär n-gram-modell, tränad **bara på Gemini** | **Närmast oss** (samma källa, en generator) |
| **Welsh 2026 (Uppsala, masteruppsats)** | Uppsatsabstracts + forumkommentarer, främst GPT-5.2; lingvistiska skillnader human vs LLM-svenska; LR på embeddings och LLM-as-judge, detekterbarhet mätt **separat per generator** | Närmaste svenska arbetet om *textens* drag; ingen överföring mellan generatorer, ingen attribution av detektorerna |
| Landberg 2024 (Chalmers, examensarbete) | Färdiga AI-detektorer/chatbotar på svensk och engelsk text | Svensk bakgrund |
| Liang m.fl. 2023 (Patterns) | Detektorer flaggar icke-modersmålstalare felaktigt | Falska positiva |
| Integrated Gradients (Sundararajan m.fl. 2017), SHAP (Lundberg & Lee 2017) | Förklarar neurala modellers beslut på tokennivå | Metod för RQ3 |

**Luckan:** Svenska saknas i de stora flerspråkiga benchmarkarna. Suvanto m.fl. tränade bara på Gemini och
testar inte nya generatorer. Welsh visar att LLM-svenska skiljer sig från mänsklig på ytan, men mäter
detekterbarheten per generator och undersöker inte vad tränade detektorer bygger på. Ingen har undersökt om
svenska detektorer överförs mellan generatorer, eller **vilka drag** de använder för olika generatorer.

Fler källor: `related-work.md`. Jämförelse med Welsh: `welsh-vs-oss.md`.

## 4. Data

### 4.1 Mänsklig text – klar ✔

`scripts/build_human_riksdag.py` → `data/human_riksdag.jsonl` (+ `human_riksdag_stats.txt`).

- **Källa:** Riksdagens öppna data, anföranden från riksmötena **2017/18, 2018/19 och 2019/20**
  (32 317 anföranden, före ChatGPT).
- **Filter:** ärende- och interpellationsdebatter, inga repliker, bara **riksdagsledamöter** (inga statsråd),
  de åtta riksdagspartierna, 150–600 ord, högst 2 anföranden per debatt.
- **Urval:** **496 anföranden, 62 per parti** (utan kvot dominerar M, som ställer flest interpellationer);
  274 interpellations- och 222 ärendedebatter; 419 unika ämnen; median 426 ord.
- **Rensning:** Word-sidhuvuden (STYLEREF), HTML, protokollnoteringar som "(Applåder)", rubrikrader och
  felaktiga mellanslag; stycken åtskilda av `\n\n`.
- **Kontroller:** skriptet avslutas med fel om något av ovanstående finns kvar, och rapporterar kända
  egenheter (bindestreck som tankstreck, raka citattecken, enstaka orddelningar från Word).
- **Lab 2-datan (2023/24, 2024/25) används inte**, eftersom den kan innehålla AI-skriven text
  (Suvanto m.fl. fann AI-innehåll i ca 6 % av motionerna 2025–2026).

### 4.1b Mänsklig text, genre 2: uppsatsabstracts – klar ✔

`scripts/build_human_diva.py` → `data/human_diva.jsonl` (samma format och kontroller som riksdagen).

- **Källa:** DiVA, svenskspråkiga studentuppsatser från 2018 (export sorterad på uppdateringsdatum, 9 999 poster).
- **Filter:** abstract enbart på svenska, 100–400 ord, titel och nyckelord finns, inga dubbletter (3 290 kandidater).
- **Urval:** 500 abstracts, 83 per ämnesområde (samhällsvetenskap fyller upp), 28 lärosäten, median 193 ord.
- Detaljer: `rapportanteckningar.md`.
- **Varför denna genre:** skriven akademisk text mot talad politisk text ger ett tydligt genreskifte;
  fristående texter av lagom längd; samma genre som Welsh (2026), vilket ger jämförbarhet.
- **Inte svensk Wikipedia:** den innehåller miljontals botgenererade artiklar (Lsjbot).

### 4.2 AI-genererad text – instruktionsprompter

Varje anförande får en egen prompt byggd från dess metadata, så att AI-texten matchar den mänskliga i ämne,
parti och längd:

```
Mänskligt anförande rd-H60985-76: parti = M, ämne = "konsekvenserna av gymnasielagen", 559 ord
        │
        ▼
"Du är riksdagsledamot för Moderaterna. Skriv ditt anförande på svenska i en debatt i Sveriges
 riksdag om konsekvenserna av gymnasielagen. Inled med 'Fru talman!' eller 'Herr talman!'.
 Längd: ca 560 ord. Skriv bara själva anförandet, utan rubrik eller kommentarer."
        │
        ├──► Generator A ──► AI-text (label: ai, generator: A)
        ├──► Generator B ──► AI-text (label: ai, generator: B)
        └──► Generator C ──► AI-text (label: ai, generator: C)
```

Abstracts: *"Skriv ett abstract på svenska till en uppsats med titeln '{titel}' och nyckelorden
{nyckelord}. Längd: ca {n} ord. Skriv bara själva abstractet, utan rubrik eller kommentarer."*

- **Generatorer (krav: ingen kostnad):** tre instruktionstränade modeller från olika familjer, två öppna lokalt
  och en stängd via gratis-API (`config/generation.json`, `scripts/generate.py`):
  - **Gemma 4** (Google; 12B 4-bit som i Lab 5, ev. 31B om minnet räcker) – bäst på svenska bland öppna
    modeller enligt EuroEval (31B), samma som Lab 5. Lokalt på skolans GPU.
  - **Mistral Small 3.2 24B** (Mistral AI; 4-bit) – samma modell som Welsh (2026). Lokalt på skolans GPU.
  - **Gemini 3.5 Flash-Lite** (Google, stängd) via Geminis gratisnivå (ca 15 anrop/min, 500/dag → ca 2 dagar
    för 996 texter) – ger en stängd modell och jämförbarhet med Suvanto m.fl. Begränsning: minsta Gemini-modellen.
  - **Reserv:** Qwen3-14B (Alibaba) lokalt, om någon av de andra inte fungerar.
  - GitHub Models är avvecklat (30 juli 2026), så det finns inget gratis API för GPT.
- **Stickprov först:** 20 texter per modell, läs dem och kontrollera svenskan och att prompten fungerar.
- **Avkodning:** fast temperatur (t.ex. 0,7); prompt, modellversion och datum sparas i en konfigfil.
- **Storlek:** per genre ca 500 mänskliga + 3 × 500 AI-texter; totalt ca **4 000 texter** (2 988 genererade).
  Räcker för ca 75 + 75 testtexter per generator och genre. Båda genrerna genereras i samma körning.

### 4.3 Rengöring efter genereringen (båda klasserna)

- Ta bort chattfraser ("Självklart! Här är…"), markdown, rubriker och kommentarer från AI-texterna.
- Samma format i båda klasserna: stycken åtskilda av `\n\n`.
- **Normalisera typografi i båda klasserna:** alla tankstrecksvarianter (" - ", "–", "—") och
  citattecken (" ” “) till samma tecken. Protokollens typografi kommer från riksdagens skrivregler, inte från
  talaren, och får inte bli en genväg för detektorn.
- **Längdkontroll:** jämför ordantalets fördelning i klasserna; kapa eller analysera längd separat vid
  stora skillnader.
- **"Dum" detektor** (bara längd, antal stycken, interpunktion): om den lyckas finns läckage att åtgärda.

### 4.4 Dataformat, uppdelning och balansering

En JSONL-rad per text:

```json
{"text_id": "rd-H60985-76-human", "source_id": "rd-H60985-76", "genre": "riksdag", "label": "human", "generator": "human", "split": "train", "n_words": 559, "text": "..."}
{"text_id": "rd-H60985-76-gemini", "source_id": "rd-H60985-76", "genre": "riksdag", "label": "ai", "generator": "gemini", "split": "train", "n_words": 548, "text": "..."}
{"text_id": "diva-0412-gemma", "source_id": "diva-0412", "genre": "abstract", "label": "ai", "generator": "gemma", "split": "test", "n_words": 201, "text": "..."}
```

- **70 / 15 / 15** (train / dev / test), uppdelat **per `source_id`** och **låst före genereringen**
  (`scripts/make_splits.py` → `data/splits.json`; riksdag 344/72/80, abstracts 350/73/77): ett anförande och dess tre
  AI-versioner hamnar alltid i samma del (annars läckage; Welsh fick AUC-skillnader på 0,03–0,23 av detta).
- Varje experiment är balanserat 1:1: mänskliga texter + en generators texter (ca 350 + 350 i träning).
- `label` är det enda detektorn tränas på; `generator` används bara för att välja data.
- Testdelen rörs inte förrän slutexperimenten.

## 5. Detektorer

| Typ | Metod | Kommentar |
|---|---|---|
| Baslinje | Majoritetsklass; "dum" detektor (längd, stycken, interpunktion) | Läckagekontroll |
| Klassisk | **Multinomial Naive Bayes** på token counts | Som Lab 2; examinatorns förslag |
| Klassisk | **TF-IDF** (ord- + teckenn-gram) + **logistisk regression** | Liknar Suvanto m.fl.; vikterna tolkningsbara |
| Neural | **Finjusterad KB-BERT**, 5 seeds | Som Lab 2; GPU |

Fokus är **inte** den bästa klassificeraren, utan att förstå skillnaderna mellan dem.

## 6. Experiment

| # | Experiment | Besvarar |
|---|---|---|
| E1 | Träna och testa på samma generator (diagonalen) | RQ1 |
| E2 | Träna på en generator, testa på alla tre: en **3×3-matris** per detektor | RQ2 |
| E3 | **Feature attribution** för NB, LR och BERT, per tränings-generator | RQ3 |
| E4 | Träna på en genre, testa på den andra (båda riktningarna), alla generatorer sammanslagna eller per generator | RQ4 |

E1 och E2 är samma körningar: varje detektor tränas tre gånger (en per generator) och testas på alla tre
testmängder. **Huvudmatrisen körs på riksdagsdatan**; samma körningar på abstracts ger en andra matris som
visar om mönstret håller i en annan genre. E4 återanvänder de tränade modellerna och testar dem på den andra
genrens testdel. Attributionen (E3) kompletteras med frågan om de viktigaste dragen är desamma i båda
genrerna.

## 7. Feature attribution (huvudanalysen)

**Globala förklaringar:**
- **Naive Bayes:** log P(ord | ai) − log P(ord | human) per ord → de mest "AI-typiska" och "mänskliga" orden.
- **Logistisk regression:** vikterna för ord- och teckenn-gram.
- **BERT:** Integrated Gradients (Captum) per token, summerat per ord och medelvärdesbildat över testmängden
  (delmängd, t.ex. 300 texter per generator).

**Lokala förklaringar:** några färgmarkerade exempeltexter (rätt, falskt positiv, falskt negativ).

**Analysfrågor:**
1. **Är dragen generatorspecifika?** Överlapp mellan topplistorna för detektorer tränade på A, B och C
   (t.ex. Jaccard på topp-50). Litet överlapp ska förklara dåliga resultat utanför diagonalen i E2.
2. **Håller modellerna med varandra?** Bygger NB, LR och BERT på samma drag, eller hittar BERT något annat?
3. **Är förklaringarna trovärdiga (faithfulness)?** Ta bort de K viktigaste dragen ur testtexterna och mät
   hur mycket AUROC faller.
4. **Kategorisering:** sortera de viktigaste dragen i typer – stilfraser ("det är viktigt att"),
   funktionsord, interpunktion, ämnesord, partispecifika ord – och jämför mellan generatorer.
5. **Genre (RQ4):** överlapp mellan topplistorna för detektorer tränade på riksdag respektive abstracts.
   Drag som finns i båda är kandidater till genreöverskridande AI-drag.

## 8. Utvärdering

- **Huvudmått:** AUROC (oberoende av tröskel).
- **Praktiskt mått:** TPR vid 1 % FPR – hur mycket AI fångas om man bara får anklaga 1 av 100 oskyldiga.
- F1 och accuracy för jämförelse med Suvanto m.fl.
- **Osäkerhet:** 5 seeds för BERT, bootstrap-konfidensintervall (1 000 omsamplingar), parat bootstrap-test
  för skillnaden mellan diagonal och utanför diagonalen.

## 9. Rapporten (6 sidor, ACL-mall)

| Avsnitt | Sidor | Innehåll |
|---|---|---|
| Inledning | 0,75 | Problem, lucka, RQ1–RQ4, bidrag |
| Bakgrund | 0,5 | M4/MULTITuDE, Suvanto, Welsh, attributionsmetoder |
| Data och generering | 1 | Två genrer, urval, prompter, rengöring, läckagekontroll, figur över dataflödet |
| Metod | 0,5 | Detektorer, experiment, attribution, mått |
| Resultat | 1,25 | Generaliseringsmatriser (heatmap, riksdag + abstracts), genreskiftet (liten tabell), AUROC och TPR @ 1 % FPR |
| Analys | 1,75 | Attribution: topplistor, överlapp mellan generatorer och genrer, faithfulness, kategorier, exempeltexter |
| Slutsats och begränsningar | 0,25 | |

Kontrollera i kursens instruktioner om referenser och begränsningar räknas in i sidantalet.

## 10. Tidsplan till 20 december (ca 70 h)

| Vecka | Datum | Innehåll | Timmar |
|---|---|---|---|
| v. 48 | 27–29 nov | ✔ Båda mänskliga dataseten, ✔ låst uppdelning, ✔ genereringsskript | 9 |
| v. 49 | 30 nov–6 dec | På skolan: `nvidia-smi`, stickprov 20 texter/modell och genre, justera prompter; full generering (2 988 texter; Gemma och Mistral lokalt, Gemini via gratis-API hemifrån). Rengöring, typografinormalisering, dum detektor. NB + LR: E1/E2 för båda genrerna, E4. Läs Suvanto, Welsh och om Integrated Gradients | 18 |
| v. 50 | 7–13 dec | KB-BERT × 3 generatorer × 5 seeds på riksdag (+ 1 seed per generator på abstracts) (GPU). Attribution för NB/LR och Integrated Gradients för BERT. Börja skriva bakgrund och data | 20 |
| v. 51 | 14–20 dec | Överlapp, faithfulness, kategorisering, genreanalys, figurer (mån–ons). Skriv klart, korrektur, lämna in (tor–sön) | 30 |
| | | **Totalt** | **77** |

GPU-tunga steg: generering (v. 49), BERT och Integrated Gradients (v. 50). Räcker inte labbdatorerna till, används Kaggle
eller Colab; spara checkpoints.

## 11. Risker

| Risk | Åtgärd |
|---|---|
| En generator skriver dålig svenska | Stickprov först; byt modell |
| Chattfraser eller format gör detektionen trivial | Rengöring + dum detektor; attributionen avslöjar kvarvarande artefakter |
| Allt blir 99 % även utanför diagonalen | Inte ett problem – då är förklaringen av *vad* som generaliserar huvudresultatet |
| GPU-tid saknas | Kaggle/Colab; färre seeds (3) och Integrated Gradients på en mindre delmängd |
| Tidsbrist | Prioritera E1/E2 på riksdag med NB och LR + deras attribution; BERT med 1 seed som reserv; RQ4 kan krympas till en tabell |
| DiVA-exporten saknar abstract eller nyckelord | Ta titel → abstract utan nyckelord; i sista hand riksdagsmotioner som genre 2 |

## 12. Extra arbete om tid finns över

I ungefärlig prioritetsordning:

1. **Typografi som läckage (ablation).** Riksdagsprotokollen skriver tankstreck som " - " och använder raka
   citattecken ("), medan LLM:er ofta skriver "–"/"—" och typografiska citattecken (” “). Skillnaden kommer
   från protokollets skrivregler, inte från talaren. Träna NB och LR både på normaliserade texter och på
   texterna som de är, och jämför: skillnaden visar hur mycket av detektionen som bara är typografi.
   Kopplas till RQ3 och diskuteras under soundness; jfr Welsh (2026), där tankstreck var en ledtråd som
   människor använde.
2. **Leave-one-generator-out:** träna på två generatorer, testa på den tredje (mer realistiskt fall av RQ2).
3. **Längdkurva:** AUROC som funktion av textlängd (50/100/200/400 ord).
4. **Stilometrisk baslinje:** LR på handgjorda mått (meningslängd, lexikal variation, interpunktion), jfr Welsh.
   Når den nära BERT är AI-signalen till stor del ytlig.
5. **Zero-shot-detektor:** log-likelihood med GPT-SW3 som poängmodell; jämförs med E2-matrisen.
6. **Fjärde generator:** AI Swedens Llama-3-8B-Instruct (svenskanpassad) – är en svenskanpassad modell
   svårare att upptäcka än en allmän?

## 13. Nästa konkreta steg

1. Hemma: lägg Gemini-nyckeln i `Projekt/.env` (`GEMINI_API_KEY=…`), `pip install openai`, kör
   `python3 scripts/generate.py --model gemini --genre all --sample 20` och läs texterna.
2. På skolan: `nvidia-smi` och `ls /courses/TDDE16/models` → välj storlekar; stickprov för `gemma` och `mistral`.
3. Justera prompter/inställningar vid behov; kör hela genereringen (Gemini: två dagars kvot).
4. Läs Suvanto m.fl. 2026 (metod och prompter).
