# Welsh (2026) jämfört med vårt projekt

Källa: Welsh, G. M. (2026). *LLM-generated Swedish: Linguistic Features, Detection, and Human Judgement.*
Masteruppsats, Uppsala universitet. PDF: `FULLTEXT01.pdf` i denna mapp. Läst 2026-11-27.

## 1. Vad de gör (kort)

- **Tre forskningsfrågor:** (1) hur skiljer sig LLM-svenska från mänsklig svenska på ytan, (2) hur påverkar
  promptdesign detekterbarheten (två prompter gjorda för att undvika detektion), (3) hur bra är svensktalande
  människor jämfört med AI-detektorer.
- **Data:** två register – 170 kandidatuppsatsabstracts från DiVA (formellt) och 1 149 forumkommentarer från
  Reddit och Flashback (informellt), alla **från före 2017**. AI-texter genereras från **titel + nyckelord**
  respektive **trådens fråga**, med svenska prompter.
- **Generatorer:** huvudsakligen **GPT-5.2** (5 276 texter totalt). Mindre set (100 dokument per klass) med
  **GPT-5.6** och **Mistral Small 3.2**.
- **Feature-analys:** 21–30 lingvistiska mått (syntax, lexikal variation, läsbarhet, hedging, interpunktion,
  NER, sentiment, perplexitet), parat Wilcoxon-test med FDR-korrigering. LLM-svenska är längre, har fler
  meningar, avviker i interpunktion och lexikal variation, nämner färre specifika namn och är mer neutral.
- **Detektion:**
  - Logistisk regression på flerspråkiga **sentence embeddings** (mpnet), 5-fold CV, **grupperat per källa**.
    AUC ca 0,80–0,97 – utom GPT-5.6 i forumtext, som låg nära slumpen.
  - **LLM-as-judge** (Claude, Gemini, DeepSeek-R1). Claude bäst, ofta 100 % på formell text; alla sämre på
    informell text. Domarnas motiveringar kodades (mallstruktur, opersonlig ton, felfrihet …).
- **Huvudfynd:** prompten som skulle undvika detektion *överkorrigerade* och gav ibland en starkare AI-signal
  för embeddingklassificeraren, men lurade LLM-domarna. Människor: 71 % balanserad accuracy på
  forumkommentarer, 62 % (ej signifikant) på abstracts.

## 2. Jämförelse

| | Welsh (2026) | Vårt projekt |
|---|---|---|
| Fråga | *Hur* skiljer sig texterna? Lurar prompter detektorer? | *Generaliserar* detektorer, och *vad* bygger de på? |
| Genrer | Uppsatsabstracts, forumkommentarer | Riksdagsanföranden, Wikipedia (ev. en tredje) |
| Mänsklig text | Före 2017 | Före hösten 2022 |
| Generering | Instruktion från titel/nyckelord eller fråga | Instruktion från metadata (parti, debattämne, längd, titel) |
| Generatorer | GPT-5.2 (+ små set GPT-5.6, Mistral) | 3+ generatorer, lika stora set |
| Detektorer | LR på embeddings; LLM-as-judge | Naive Bayes, TF-IDF + LR, finjusterad KB-BERT |
| "Över generatorer" | Separerbarhet mätt **separat per generator** (CV inom samma generator) | **Träna på en generator, testa på en annan** (3×3-matris, leave-one-out) |
| Över genrer | Separat per register | **Träna på en genre, testa på den andra** |
| Förklaring | Lingvistiska mått på *texterna*; LLM-domarnas motiveringar | **Feature attribution** på *detektorerna* (NB/LR-vikter, Integrated Gradients för BERT) |
| Människor | Ja (quiz) | Nej |

**Slutsats:** de överlappar på "eget svenskt dataset + instruktionsgenerering + vad skiljer texterna åt",
men **ingen** överföring mellan generatorer eller genrer, och ingen attribution av vad tränade detektorer
faktiskt använder. Vår lucka står kvar – och blir skarpare med Welsh som referens.

## 3. Vad vi kan använda

1. **Stöd för instruktionsprompter (examinatorns förslag).** Welsh genererar från titel/nyckelord och
   fråga, på svenska, med "Skriv bara kommentaren, inget annat" för att undvika chattfraser. Citera som
   förebild och återanvänd idén med en sådan rad i våra prompter.
2. **Gruppera split per källa – med siffror.** När de grupperade sin CV per källa ändrades AUC med 0,03–0,23.
   Det är ett bra citat för varför vi delar upp per `source_id` (Soundness).
3. **Deras lingvistiska mått som hypoteser till RQ4.** Testa om våra detektorer faktiskt använder dragen
   Welsh hittade: meningslängd, interpunktion (särskilt tankstreck), lexikal variation (TTR/MATTR),
   andel namngivna entiteter. Konkret:
   - beräkna 5–8 av måtten för alla texter,
   - korrelera dem med BERT:s poäng och se om de topprankade NB/LR-dragen hör till samma kategorier,
   - jämför per generator: är signalerna samma för Gemma, Qwen och GPT?
4. **En tolkningsbar "stilometrisk" baslinje.** LR på bara de handgjorda måtten. Om den når nära BERT är
   AI-signalen till stor del ytlig; om inte, fångar BERT något djupare. Billigt och lätt att tolka.
5. **Embedding + LR som extra detektor (kopplar till Lab 1 och 4).** Samma upplägg som Welsh, men med
   EmbeddingGemma2 från labbarna. Gör att våra resultat går att jämföra direkt med deras.
6. **Registereffekter.** Welsh fann att signalerna ändrar riktning mellan register. Det är ett skäl att
   förvänta sig att genreskiftet (RQ3) blir svårt – bra att lyfta i hypoteserna.
7. **Nyare modeller är svårare.** GPT-5.6 i forumtext var nästan omöjlig för embeddingklassificeraren.
   Motiverar att ta med minst en aktuell stor modell bland generatorerna.
8. **Deras framtida arbete = vårt projekt.** De föreslår fler genrer (nämner nyheter), fler och öppna
   modeller och skriver att feature-analysen bara gjordes på en generator. Vi kan citera det direkt.
9. **Valfri tredje genre för direkt jämförelse:** kandidatuppsatsabstracts från DiVA (före 2022), samma
   genre som Welsh. Då kan vi jämföra AUC med deras och testa vår genreöverföring mot en genre de redan
   beskrivit.

## 4. Ändringar i planen (förslag)

- Lägg Welsh (2026) och Hintze (2026) i bakgrunden, och formulera om luckan (nedan).
- Lägg till **stilometrisk baslinje** (punkt 4) och ev. **EmbeddingGemma2 + LR** (punkt 5).
- I attributionsanalysen (E4): koppla resultaten uttryckligen till Welshs mått (punkt 3).
- Valfri tredje genre: DiVA-abstracts (punkt 9) i stället för nyheter.

## 5. Gapformulering (engelska, för rapporten)

> Welsh (2026) shows that LLM-generated Swedish differs from human Swedish on a range of surface features
> and measures detectability separately for each generator, using an embedding classifier and LLM judges.
> Suvanto et al. (2026) detect LLM content in Swedish parliamentary motions with a classifier trained on a
> single generator. Neither tests whether detectors trained on one generator or genre transfer to another,
> or which cues trained detectors actually rely on. This project addresses both, using cross-generator and
> cross-genre evaluation together with feature attribution.
