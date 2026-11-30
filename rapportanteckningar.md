# Rapportanteckningar – data och beslut

Alla projektfiler ligger i `TDDE16/Projekt/`; sökvägar nedan är relativa till den mappen.

Underlag för att skriva rapporten (avsnitten Data, Metod och Begränsningar). Uppdateras allt eftersom.
Senast uppdaterad: 2026-11-27 (urval 500 per genre, öppna generatorer, låst uppdelning). Siffrorna kommer från `data/*_stats.txt`; kör skripten igen så skrivs de om.

---

## 1. Översikt

| | Genre 1: riksdagsanföranden | Genre 2: uppsatsabstracts |
|---|---|---|
| Typ av text | Talad politisk text (protokollförd) | Skriven akademisk text |
| Källa | Riksdagens öppna data (data.riksdagen.se), "Anföranden", JSON | DiVA (diva-portal.org), export "CSV all metadata version 2" |
| Period | Riksmötena 2017/18, 2018/19, 2019/20 | 2018 |
| Skript | `scripts/build_human_riksdag.py` | `scripts/build_human_diva.py` |
| Utdata | `data/human_riksdag.jsonl` | `data/human_diva.jsonl` |
| Antal mänskliga texter | 496 (62 per parti) | 500 |
| Ord per text | 157–600, median 426, medel 410 (kvartiler 302–512) | 100–397, median 193, medel 204 (kvartiler 151–244) |
| Totalt antal ord | 203 381 | 102 065 |
| Prompt till generatorn byggs av | parti + debattens ämne + längd | titel + nyckelord + längd |

**Varför före hösten 2022:** ChatGPT släpptes 30 november 2022. Text skriven efter det kan redan vara
AI-genererad eller AI-påverkad: Suvanto m.fl. (2026) fann AI-innehåll i ca 6 % av riksdagsmotionerna
2025–2026, och Hintze (2026, citerad i Welsh 2026) fann tydliga språkliga skiften i svenska uppsatser i DiVA
efter november 2022. Därför används inte heller Lab 2-datan (riksmöten 2023/24 och 2024/25).

Båda skripten är deterministiska (`SEED = 42`), avslutas med fel om någon hård kvalitetskontroll slår till,
och skriver statistiken till `data/human_riksdag_stats.txt` respektive `data/human_diva_stats.txt`.

---

## 2. Genre 1: riksdagsanföranden

### 2.1 Källa
- Riksdagens öppna data, datasetet "Anföranden" i JSON-format, en fil per anförande.
  Nedladdat 2026-11-27 för riksmötena 2017/18 (12 473 anföranden), 2018/19 (9 387) och 2019/20 (10 457):
  totalt **32 317 anföranden**.
- Fält som används: `anforandetext`, `parti`, `talare`, `avsnittsrubrik` (debattens rubrik),
  `kammaraktivitet` (debattyp), `replik`, `dok_rm`, `dok_datum`, `dok_id`, `anforande_nummer`.
- Texterna är **protokoll**: anförandena är talade och har skrivits ner av riksdagens stenografer/redaktörer.
  Interpunktion och typografi följer alltså protokollets skrivregler, inte talarens.

### 2.2 Filtrering (i den ordning skriptet gör den)

| Steg | Kvar efter steget | Bort |
|---|---|---|
| Alla anföranden | 32 317 | |
| Ta bort repliker (`replik = Y`) – korta svar som inte står på egna ben | 21 138 | 11 179 |
| Behåll ärende- och interpellationsdebatter (inte frågestunder, statsministerns frågestund m.m.) | 13 003 | 8 135 |
| Behåll de åtta riksdagspartierna (bort: talmän, kungen, utan parti) | 12 827 | 176 |
| Längd 150–600 ord efter rensning | 8 406 | 4 421 |
| Ämne kunde tas ur rubriken | 8 406 | 0 |
| Bara riksdagsledamöter (inga statsråd/ministrar) | **4 827 kandidater** | 3 579 |

**Motiveringar:**
- *Ärende- och interpellationsdebatter:* ärendedebatter har rena ämnesrubriker (utskottsbetänkandets titel);
  interpellationsdebatter har rubriker som "Svar på interpellation 2017/18:431 om myggbekämpning", där ämnet
  tas efter "om".
- *150–600 ord:* tillräckligt långt för att vara ett riktigt anförande; taket gör att texterna ryms ungefär
  i BERT:s 512 tokens utan att behöva kapas mitt i (ärendedebatternas huvudanföranden har median ca 800 ord).
- *Bara ledamöter:* statsråden 2017–2020 kom nästan bara från S och MP (regeringspartierna), så med dem blir
  S kraftigt överrepresenterat (391 av 999 i en tidig version); dessutom blir alla texter skrivna i samma roll,
  så en enda promptmall räcker.

### 2.3 Rensning av texten (`clean_text`)
1. Word-fält: sidhuvuden inlagda som egna stycken, `<p> STYLEREF Kantrubrik \* MERGEFORMAT <rubrik></p>` –
   fanns i ca hälften av alla filer (6 210 av 12 473 i 2017/18). Tas bort helt.
2. HTML: `<p>`-stycken blir styckesbrytning (`\n\n`); övriga taggar (t.ex. `<em>`) tas bort utan mellanslag
   (annars blev det "frågor ." med mellanslag före punkt). HTML-entiteter avkodas.
3. Protokollnoteringar: "(Applåder)", "(forts. § 10)" m.fl. tas bort – fanns i 169 av texterna i urvalet och
   hade varit en perfekt "mänsklig" ledtråd för detektorn.
4. Rubrikrad som första stycke (t.ex. "Kriminalvårdsfrågor" före "Fru talman!") tas bort.
5. Tomma stycken och överflödiga blanksteg tas bort.

### 2.4 Urval
- Högst **2 anföranden per debatt** (samma `dok_id` + rubrik), för spridning över ämnen.
- **Partibalanserat: 62 per parti** (M, S, SD, KD, C, V, L, MP) = 496 (500 går inte jämnt att dela på 8).
  Utan kvot dominerar M (418 av 999 i en tidig version), eftersom interpellationer mest ställs av oppositionen
  och M var största oppositionsparti 2017–2020.
- **Storlek 500 per genre** (inte 1 000): räcker för en testmängd på ca 75 + 75 texter per generator och genre
  (med bootstrap-intervall), och håller genereringen inom gratis beräkningsresurser. Jfr Welsh (2026), som
  jämförde generatorer på 100 dokument per klass. Skrivs som begränsning.

### 2.5 Slutligt urval (496 anföranden)
- Riksmöte: 2017/18 205, 2018/19 119, 2019/20 172 (2018/19 är kortare p.g.a. valet 2018).
- Debattyp: interpellationsdebatt 274, ärendedebatt 222.
- Parti: 62 vardera. Roll: 496 ledamöter.
- 419 unika ämnen. 474 börjar med "Herr/Fru talman!"; alla börjar med "Herr/Fru …" (t.ex. "Fru förste vice
  talman!").
- Sparade fält: `source_id` (`rd-<dok_id>-<anforande_nummer>`), `riksmote`, `datum`, `debattyp`, `rubrik`,
  `amne`, `parti`, `roll`, `titel`, `talare`, `n_words`, `text`.

### 2.6 Kända egenheter (medvetet orörda)
- **Bindestreck som tankstreck (" - ")** i 233 texter; raka citattecken i 49. Kommer från protokollets
  typografi → normaliseras i båda klasserna efter genereringen (avsnitt 4).
- **Orddelningar från Word**, t.ex. "tillgäng-lighet", "flygpassa-geraruppgifter": ett tiotal faktiska fall
  (kontrollen flaggar 36 texter, men de flesta är riktiga sammansättningar som "tv-marknaden",
  "hbtq-personer"). För få och för svåra att skilja automatiskt för att rätta.
- **Dialoginslag i interpellationsdebatter** ("Tack, ministern, för svaret"): anförandena svarar på
  varandra, medan AI-texten genereras utan föregående inlägg. Begränsning att nämna.

---

## 3. Genre 2: uppsatsabstracts från DiVA

### 3.1 Källa
- DiVA, Utsökning/Skapa flöden: publikationstyp studentuppsats, språk svenska, år **2018**,
  format "CSV all metadata version 2", **sorterad på senast uppdaterad**, 9 999 poster (DiVAs maxgräns per
  uttag). Exporterad 2026-11-27. Filen: `data/diva/export_2018.csv`.
- **Varför inte sorterad på titel:** en första export sorterades på titel och kapades vid 9 999 – 9 217 av
  titlarna började på "A" (mest "Att …"). Den kasserades (ligger i `data/_gamla_exporter/`).
- Exporten når taket, så den täcker troligen inte alla uppsatser från 2018; eftersom sorteringen är på
  uppdateringsdatum (inte innehåll) bedöms det inte snedvrida urvalet.
- Fält som används: `PID`, `Title`, `Abstract`, `Keywords`, `Language`, `PublicationType`, `Year`,
  `Categories`, `ThesisLevel`, `Name` (lärosäte).

### 3.2 Filtrering (i den ordning skriptet gör den)

| Steg | Kvar efter steget | Bort |
|---|---|---|
| Alla poster i exporten | 9 999 | |
| Dubbletter (PID), fel språk/typ, år utanför 2015–2021 | 9 999 | 0 |
| Titel (minst 3 ord) och nyckelord finns | 8 341 | 1 658 |
| Abstract finns (inte tomt efter rensning) | 7 947 | 394 |
| Abstract enbart på svenska (bort: engelska och blandade sv+en) | 3 564 | 4 383 |
| Längd 100–400 ord | 3 293 | 271 |
| Dubblerade abstracttexter | **3 290 kandidater** | 3 |

**Motiveringar:**
- *Bara svenska abstracts:* många svenska uppsatser har engelskt abstract eller båda språken i samma fält.
  Blandade tas bort hellre än att klippas isär (osäkert var gränsen går). Språket bedöms grovt med andelen
  vanliga svenska resp. engelska funktionsord, per stycke och för hela texten.
- *Nyckelord krävs:* behövs till prompten (titel + nyckelord → abstract), som i Welsh (2026).
- *100–400 ord:* fristående abstracts av normal längd; ryms i BERT.

### 3.3 Rensning
1. HTML till stycken (`\n\n`), entiteter avkodas, mellanslag före skiljetecken tas bort.
2. Rubrikstycken som "Sammanfattning", "Abstract", "SAMMANFATTNING" tas bort.
3. Nyckelordsrader i abstractet ("Nyckelord: …", "Keywords: …") tas bort.
4. Titel: engelsk översättning i parentes i slutet tas bort, t.ex.
   "Att omges av bilder : En studie om bilder i en skolkontext (To be surrounded by pictures …)".
5. Nyckelord: delas på `;` eller `,`, dubbletter bort, högst 8. (Ofta både svenska och engelska nyckelord –
   lämnas som de är.)

### 3.4 Urval
- **Lika många per ämnesområde där det går** (första siffran i den nationella forskningsämnes-
  klassificeringen i `Categories`): 83 vardera för naturvetenskap, teknik, medicin och hälsa, humaniora och
  konst; samhällsvetenskap 167 (fyller upp, eftersom lantbruk/veterinär nästan saknas i exporten); okänt 1.

### 3.5 Slutligt urval (500 abstracts)
- År: 2018. **28 lärosäten**, inget över ca 12 % (Mittuniversitetet 58, Mälardalens högskola 52,
  Högskolan i Gävle 44, Luleå tekniska universitet 44, Karlstads universitet 40, …).
- Nivå: mest kandidatuppsatser (209), därefter yrkesexamen avancerad (92) och grund (91), m.fl.
- 21 titlar börjar med "Att" (jfr 395 av 1 000 i den titelsorterade exporten).
- Sparade fält: `source_id` (`diva-<nummer>`), `pid`, `ar`, `titel`, `nyckelord`, `omrade`, `kategorier`,
  `niva`, `n_words`, `text`.

### 3.6 Kända egenheter
- **Strukturerade abstracts** ("Bakgrund: … Syfte: … Metod: …"), vanligt inom vården. En riktig
  genrekonvention → behålls (61 av 500).
- Typografi (finns i båda riktningarna, både " - " och "–", raka och typografiska citattecken) → normaliseras
  efter genereringen.
- Ämnesområdena är inte helt balanserade (se 3.4); speglar vad som finns i DiVA.

---

## 4. Planerat efter genereringen (båda klasserna, båda genrerna)

- Ta bort chattfraser ("Självklart! Här är …"), markdown, rubriker och kommentarer från AI-texterna.
- Samma format: stycken åtskilda av `\n\n`.
- **Typografinormalisering i båda klasserna:** alla tankstrecksvarianter (" - ", "–", "—") och citattecken
  (" ” “) till samma tecken. Motivering: i riksdagsdatan kommer typografin från protokollets skrivregler, inte
  från talaren; annars kan detektorn skilja klasserna på ett tecken i stället för på språket. En ledamot som
  läser upp ett AI-skrivet anförande får ändå stenografernas typografi i protokollet.
  (Extra om tid finns: jämför med onormaliserade texter för att mäta hur mycket som bara är typografi.)
- Längdkontroll mellan klasserna; "dum" detektor (längd, antal stycken, interpunktion) som läckagekontroll.
- Uppdelning 70/15/15 **per `source_id`**: ett mänskligt dokument och dess tre AI-versioner hamnar alltid i
  samma del. (Welsh 2026 fick AUC-skillnader på 0,03–0,23 när de inte grupperade per källa.)
  **Låst 2026-11-27, före genereringen:** `scripts/make_splits.py` → `data/splits.json`, stratifierat på parti
  (riksdag) resp. ämnesområde (abstracts). Riksdag: train 344, dev 72, test 80. Abstracts: train 350, dev 73,
  test 77. Skriptet vägrar skriva över filen, så uppdelningen kan inte ändras i efterhand av misstag.

---

## 5. Generatorer och prompter

Krav: **ingen kostnad.** Två öppna modeller lokalt på skolans GPU:er och en stängd via gratis-API
(inställningar i `config/generation.json`, generering med `scripts/generate.py`, utdata i `data/generated/`):

| Nyckel | Modell | Familj | Körs | Motivering |
|---|---|---|---|---|
| `gemma` | Gemma 4 (12B, 4-bit, som i Lab 5; ev. 31B om GPU-minnet räcker) | Google | Lokalt | Öppna vikter (Apache 2.0), 140+ språk; EuroEval svenska: 31B rank 5, 12B rank 8 (bättre än Gemma 3); öppen motsvarighet till Gemini; samma som i Lab 5 (se 5.1) |
| `mistral` | Mistral Small 3.2 24B Instruct (4-bit) | Mistral AI | Lokalt | Europeisk, annan familj än Google; Mistralfamiljen standardgenerator (RAID, PAN, MultiSocial); svenska stöds officiellt, EuroEval rank 8; Welsh använde den för generaliseringstest (se 5.1) |
| `gemini` | Gemini 3.5 Flash-Lite | Google (stängd) | Gemini API, gratisnivå | Stängd modell som i praktiken används; jämförbarhet med Suvanto m.fl. (Gemini) |
| (`qwen`) | Qwen3-14B (reserv) | Alibaba | Lokalt | Används bara om någon av ovanstående inte fungerar |

- **Gemini-gratisnivån:** ca 15 anrop/min och 500 anrop/dag för Flash-Lite (kontrollerat av utvecklare i
  AI Studio, okt–nov 2026; kolla egna kvoten på aistudio.google.com/rate-limit). 996 texter ≈ 2 dagar.
  Projektet ligger på Free tier utan faktureringskonto → kan inte kosta något. Begränsning att skriva: det är
  Googles minsta modell, inte flaggskeppet; stängda modeller kan ändras utan förvarning (ange datum).
- **Ingen GPT:** GitHub Models (gratis GPT-tillgång) avvecklades 30 juli 2026
  (https://github.blog/changelog/2026-08-09-github-models-is-now-retired/), och OpenAI har ingen gratisnivå.
  Gemma 4 och Gemini är båda från Google – två av tre generatorer från samma företag, men olika modelltyper
  (öppen vs stängd). Nämns som begränsning.
- **Fyll i när det körts:** exakta modell-ID:n och revisioner, GPU (typ, minne), transformers-version,
  datum. Skriptet loggar allt detta i varje utdatarad (`backend`, `generated_at`).
- **Avkodning:** temperatur 0,7, top-p 0,95, max_new_tokens = 2,5 × målängden + 100 (samma för alla).
- **Målängd i prompten** = den mänskliga textens ordantal avrundat till närmaste 10.
- Promptmallar (svenska):
  - Riksdag: *"Du är riksdagsledamot för {parti}. Skriv ditt anförande på svenska i en debatt i Sveriges
    riksdag om {ämne}. Inled med "Fru talman!" eller "Herr talman!". Längd: ca {n} ord. Skriv bara själva
    anförandet, utan rubrik eller kommentarer."*
  - Abstract: *"Skriv ett abstract på svenska till en uppsats med titeln "{titel}" och nyckelorden
    {nyckelord}. Längd: ca {n} ord. Skriv bara själva abstractet, utan rubrik eller kommentarer."*
- **[Inaktuell – Gemini ingår nu, se tabellen ovan. Behålls tills vidare som historik.]**
  **Ingen stängd modell (GPT, Gemini, Claude)** – en begränsning att skriva: de mest använda modellerna i
  praktiken är stängda, och jämförbarheten med Suvanto (Gemini) försvinner. Undersökta gratisalternativ:
  GitHub Models avvecklades 30 juli 2026 (https://github.blog/changelog/2026-08-09-github-models-is-now-retired/);
  Geminis gratisnivå har små dagskvoter. Valfritt extra: ett mindre antal Gemini-texter via gratisnivån
  (backend `openai_compat` finns i skriptet).
- Fördelar med öppna modeller att lyfta: full reproducerbarhet (fasta vikter), exakt dokumenterad version,
  möjlighet till white-box-analys.

### 5.1 Motivering av generatorvalen utifrån tidigare forskning

*Litteratursökning 2026-11-29. Uppgifterna är kontrollerade mot arXiv, ACL Anthology och CEUR, utom där det står (?).*

**Vilka generatorer tidigare arbeten använder**

| Arbete | Gemma | Mistral |
|---|---|---|
| M4, M4GT-Bench, MAGE, MGTBench, DetectRL (2023–24) | – | – |
| RAID (Dugan m.fl., ACL 2024) | – | Mistral 7B, bas och chatt |
| MultiSocial (Macko m.fl., ACL 2025); CEAID (Macko & Kopal 2025) | bara som detektor | Mistral-7B-Instruct-v0.2 |
| Beemo (Artemova m.fl., NAACL 2025); LLM-DetectAIve (Abassy m.fl. 2024) | gemma-2b/7b-it, Gemma-2-9B | Mistral-7B, Mixtral-8x7B |
| OpenTuringBench (La Cava & Tagarelli, EMNLP 2025) | gemma-2-9b-it | Mistral-7B-Instruct-v0.3 |
| COLING 2025 GenAIDetect Task 1 (Wang m.fl. 2025) | gemma-7b-it, gemma2-9b-it (träning) | Mixtral-8x7B (träning); NorMistral-7B (norskt testset) |
| PAN 2024 / PAN 2025 Voight-Kampff (Bevendorff m.fl.) | Gemma (delmoment 2, 2025) | Mistral-7B-v0.2, Mixtral-8x7B; Ministral-8B |
| M-DAIGT 2025; Xia m.fl. 2026 | – | Mistral-7B-v0.2; Mistral-Large-2411 |
| **Svenska:** Suvanto m.fl. 2026 (motioner) | Gemma 3 testad men **bortvald** för dålig svenska | – |
| **Svenska:** Welsh (Uppsala, GitHub ginawelsh/masters_thesis) | – | Mistral Small 3.2 (sekundärt set) |

Luckor:
- Ingen shared task eller benchmark har svenska. Det nordiska som finns är norska i COLING 2025 och GPT-SW3 som "breaker" i PAN 2024.
- Ingen detektionsstudie har text från Gemma 4 eller text från Gemma på svenska.

**Mistral Small 3.2**
- **Standardval i fältet.** Mistralfamiljen är generator i RAID, MultiSocial, CEAID, PAN 2024/2025, COLING 2025 och M-DAIGT. Small 3.2 är den aktuella efterföljaren, så resultaten går att jämföra.
- **Svenska.** Svenska finns bland de listade språken på modellkortet för Mistral Small 3.1 (Apache 2.0). På EuroEvals svenska topplista ligger Small 3.2 på rank 8, nära Gemini 3.5 Flash-Lite (rank 7).
- **Annan familj.** Detektorer generaliserar dåligt till okända modellfamiljer (M4; MULTITuDE: OpenAI- och Meta-familjerna bildar kluster och överföringen mellan dem är negativ; DetectRL). En europeisk modell från ett annat företag än Google ger ett verkligt test mellan familjer.
- **Welsh.** Huvudgeneratorn där är GPT-5.2. Mistral Small 3.2 används i ett mindre set för att testa generalisering mellan generatorer. Formulera det så: "som Welsh använde för att testa generalisering". Uppsatsen hittades inte i DiVA, och årtal och nivå (kandidat eller master) är oklara.
- **Risk.** I WETBench följde Mistral inte prompterna på vietnamesiska (?). Kontrollera att modellen följer prompten på svenska.

**Gemma 4**
- **Följer trenden.** Gemma saknas i benchmarks från 2023–24 men finns från 2025 (OpenTuringBench, COLING 2025, PAN 2025, Beemo), dock bara Gemma 1 och 2 på engelska. Svensk Gemma 4-text är nytt.
- **Öppen och stängd modell inom samma familj.** Gemma 4 bygger på forskningen bakom Gemini 3 (Googles blogg, 2 april 2026). Tillsammans med Gemini Flash-Lite blir det en jämförelse mellan öppen och stängd modell från samma tillverkare. Ingen shared task har den designen. Det gör att begränsningen "två Google-modeller" också blir en designpoäng.
- **Svensk kvalitet.** På EuroEval (svenska, generativ) ligger gemma-4-31B-it på rank 5 och gemma-4-12B-it på rank 8, före gemma-3-27b-it (9), Llama-3.1-8B (16) och GPT-SW3 (38). Obs: Gemma 4 är bara utvärderad på valideringsdata, och rank 1–4 är okontrollerade. Skriv därför inte "bästa öppna modell" utan att först ha kollat euroeval.com.
- **Bemöt Suvanto m.fl. öppet.** De valde bort Gemma 3 och Llama 3.1 för att den svenska texten var "rather poor". Citera det, visa förbättringen på EuroEval och granska ett urval av egna texter.
- **Licens och storlek.** Gemma 4 är den första Gemma-versionen under Apache 2.0 (tidigare egen Gemma-licens). Tekniska rapporten arXiv:2607.02770 nämner inte språk eller licens, så citera Googles blogg för de uppgifterna. Att 12B-varianten finns i lanseringen är oklart (?), eftersom bloggen listade fyra storlekar.

**Gemensamt: öppna vikter ger white-box-analys**
- DetectGPT är "most suited to the white-box setting" (Mitchell m.fl. 2023). Fast-DetectGPT når i snitt AUROC 0,989 i white-box mot 0,968 i black-box (Bao m.fl. 2024).
- Med Gemma och Mistral kan log-sannolikheterna räknas lokalt. Gemini blir black-box-fallet, så projektet mäter vad det kostar när poängsättaren inte är generatorn.
- Binoculars med Falcon-paret har låg recall på andra språk än engelska (Hans m.fl. 2024). VietBinoculars når AUC över 0,99 med en vietnamesisk poängsättare (PhoGPT). En poängsättare som är stark på svenska spelar alltså roll.
- Gemma som detektor: Gemma-2-9b-it var bäst bland flerspråkiga finjusterade detektorer (Macko m.fl. 2025, arXiv:2503.15128). En modell med gemma-2-2b vann den flerspråkiga deltävlingen i COLING 2025. Gemma-3-27B ingick i det bästa zero-shot-paret för polska (Wróbel, PolEval 2025).
- Ingen har publicerat Fast-DetectGPT eller Binoculars med Gemma eller Mistral som poängsättare på nordisk text. Det är ännu en lucka.

**Stöd för detektorvalen**
- *TF-IDF + LR:* Suvanto m.fl. når F1 0,969 med uni- och bigram på svenska motioner. TF-IDF-SVM var den starkaste baslinjen i PAN 2025 och kom trea bland systemen i PAN 2024.
- *KB-BERT:* finjusterade encoders (XLM-R, mDeBERTa) toppar MULTITuDE och M4 och vann IberAuTexTification 2024. Ingen tidigare detektionsstudie med KB-BERT hittades. XLM-R är en rimlig jämförelse.
- *Fast-DetectGPT och Binoculars:* officiella zero-shot-baslinjer i PAN 2024 (med Falcon-7B eller Mistral-7B som poängsättare) och i RAID. Rapportera även recall vid låg FPR, som Binoculars gör.
- *Begränsning eller framtida arbete:* de senaste vinnarna är finjusterade decoder-LLM:er (Llama-2 i SemEval 2024, Mistral med Llama-2 i PAN 2024, Qwen3 i PAN 2025).
- *Relaterat arbete att nämna:* GPT-SW3, en svensk generator i PAN 2024 (ELOQUENT), och Landberg (2024, Chalmers): svensk text från ChatGPT-4 upptäcktes sämre än engelsk av kommersiella verktyg.

**Källor (generatorval)**
- Dugan m.fl. 2024, RAID, ACL 2024, arXiv:2405.07940
- Wang m.fl. 2024, M4, EACL 2024; M4GT-Bench, ACL 2024, arXiv:2402.11175
- Wang m.fl. 2024, SemEval-2024 Task 8, aclanthology.org/2024.semeval-1.279
- Macko m.fl. 2023, MULTITuDE, EMNLP 2023, arXiv:2310.13606
- Macko m.fl. 2025, MultiSocial, ACL 2025, arXiv:2406.12549
- Macko & Kopal 2025, CEAID, arXiv:2509.26051
- Macko, Moro & Srba 2025, arXiv:2503.15128
- La Cava & Tagarelli 2025, OpenTuringBench, EMNLP 2025, arXiv:2504.11369
- Artemova m.fl. 2025, Beemo, arXiv:2411.04032
- Wang m.fl. 2025, GenAIDetect Task 1, arXiv:2501.11012
- Bevendorff m.fl., PAN 2024 (CEUR Vol-3740) och PAN 2025 (CEUR Vol-4038)
- Mitchell m.fl. 2023, DetectGPT, arXiv:2301.11305
- Bao m.fl. 2024, Fast-DetectGPT, ICLR 2024, arXiv:2310.05130
- Hans m.fl. 2024, Binoculars, ICML 2024, arXiv:2401.12070
- Nguyen & Akilesh 2025, VietBinoculars, arXiv:2509.26189
- Wróbel 2025, PolEval 2025, aclanthology.org/2025.poleval-main.5
- Suvanto m.fl. 2026, arXiv:2606.14209
- Landberg 2024, Chalmers (odr.chalmers.se)
- Gemma 4: arXiv:2607.02770 och Googles blogg 2026-04-02
- Mistral Small 3.1/3.2: modellkort på Hugging Face
- EuroEval: euroeval.com/leaderboards (läst 2026-11-29)

---

## 6. Avvägda och bortvalda alternativ (för metod/begränsningar)

- **Svensk Wikipedia som genre:** bortvald – innehåller miljontals botgenererade artiklar (Lsjbot), så den
  "mänskliga" klassen vore inte mänsklig; LLM:er har dessutom tränats på Wikipedia.
- **Riksdagsmotioner som genre 2:** möjlig reserv (samma källa, Suvanto m.fl.), men långa och mallstyrda
  ("Förslag till riksdagsbeslut", "Motivering").
- **Nyheter:** vanligt i andra studier (RAID, MULTITuDE), men svenska nyhetstexter är upphovsrättsskyddade
  och svåra att få i bulk.
- **Prefix-fortsättning** (LLM:en fortsätter de första ca 50 orden): ersatt av instruktionsprompter efter
  examinatorns förslag; instruktionsprompter motsvarar dessutom hur AI faktiskt används.
- **Statsråd i riksdagsdatan:** bortvalda (partiskevhet, olika roller).

---

## 7. Utkast till dataavsnitt (engelska)

> **Human-written text.** We use two genres written before the release of ChatGPT (November 2022).
> *Parliamentary speeches:* from the Swedish Riksdag's open data we collected all 32,317 speeches from the
> 2017/18–2019/20 sessions and kept non-reply speeches by members of parliament (excluding ministers) in
> committee-report and interpellation debates, with 150–600 words after cleaning (4,827 candidates). We
> removed Word field codes, HTML, transcript annotations such as "(Applause)" and heading lines, and sampled
> 496 speeches, 62 per party, with at most two speeches per debate (419 distinct topics; median 426
> words). *Thesis abstracts:* from DiVA we exported 9,999 Swedish-language student theses from 2018 and kept
> those with a title, keywords and an abstract written entirely in Swedish of 100–400 words (3,290
> candidates). We sampled 500 abstracts balanced across research areas where possible (28 institutions;
> median 193 words).
>
> **Machine-generated text.** For every human text we built an instruction prompt from its metadata
> (party, debate topic and length for speeches; title, keywords and length for abstracts) and generated one
> text with each of three instruction-tuned models (open-weight Gemma 4 and Mistral Small 3.2, run locally, and the proprietary Gemini 3.5 Flash-Lite via
> its free API tier), giving
> 3 × 996 = 2,988 machine-generated texts. Splits (70/15/15) are made per source text before generation, so
> a human text and its three generated counterparts always fall in the same split.

---

## 8. Källor att citera för datadelen

- Riksdagens öppna data: https://data.riksdagen.se (dataset "Anföranden"; ange nedladdningsdatum).
- DiVA: https://www.diva-portal.org (ange exportdatum och sökvillkor).
- Suvanto m.fl. (2026), arXiv:2606.14209 – AI-innehåll i motioner; samma källa.
- Welsh (2026), Uppsala universitet – svenska abstracts; gruppering per källa; prompt titel + nyckelord.
- Hintze (2026) – skiften i svenska uppsatser efter 2022 (referens i Welshs bibliografi).
- RAID (Dugan m.fl. 2024) och M4 (Wang m.fl. 2024) – abstracts som standardgenre.
- Gemma 4 Technical Report (arXiv:2607.02770), EuroEval (https://euroeval.com/leaderboards/).
