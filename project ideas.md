# TDDE16 – Projektidéer

Mål: betyg 5 (5× A, eller 4× A + 2× C).

## Idé 1: Lär sig modellen parti eller regeringsroll? (bygger på Lab 2)

**Forskningsfråga:** Lär sig en partiklassificerare på riksdagsanföranden partiets
ideologi, eller om partiet sitter i regering/opposition?

**Bakgrund:** Hirst m.fl. (2014) visade att "ideologiklassificerare" på kanadensisk
parlamentsdata till stor del lärde sig regerings-/oppositionsstatus. Regeringsbytena
2022 (och 2014) i Sverige ger naturliga experiment.

**Data:** Riksdagens öppna data, anföranden (fält: id, text, party, wing).
Lab 2-datan (2023/24, 2024/25) täcker bara en regering → hämta 2018/19–2021/22
(och 2010–2014 för replikering). Egen rolltabell per parti och period.

**Upplägg:**
1. Träna BERT (som Lab 2) på 2018–2022.
2. Test A: samma period. Test B: 2022–2025 (efter bytet). Exkludera hösten 2026.
3. Jämför F1-tapp per parti: bytte roll vs. inte (V som kontroll).
4. Förväxlingsmatriser: gissas partier med samma roll oftare?
5. Ablation: maskera namn, titlar, regeringsord.
6. Replikera på bytet 2014.

**Mot kriterierna:**
| Kriterium | Bedömning |
|---|---|
| Problem & kontext | A möjligt – kräver läsning (Hirst m.fl., shortcut learning) |
| Presentation | A möjligt – designfigur, F1-tapp, förväxlingsmatriser |
| Experimentell uppsättning | Risk – kräver anpassning av Hirst m.fl. och/eller annotering (300–500 anföranden: försvarar/kritiserar regeringen) |
| Soundness | Starkt A – tidsskifte, störfaktor, klassobalans, talarläckage |
| Utvärdering & analys | Starkt A – ablation, felanalys, replikering |
| Tolkning | A möjligt – 3–5 seeds, bootstrap-KI, signifikanstest |

**Status:** Genomförbar men känns inte så rolig. Brainstorma vidare.

## Andra idéer (från första brainstormen)
- LLM-sammanfattningars trohet (Lab 5) – annotera faktafel, ROUGE vs. mänsklig bedömning
- Entitetslänkning i riksdagstext (Lab 3) – domänskifte, egen annotering
- Stabilitet i topic-modeller (Lab 4) – LDA vs. BERTopic över seeds, word intrusion
- Upptäckt av AI-genererad svensk text – generalisering mellan generatorer

## Nya idéer – konsultrelevanta
- **Kompetenser i jobbannonser (L3 + L4):** extrahera kompetenser ur Platsbankens historiska annonser (JobTech), länka till ESCO, följ trender över tid (t.ex. AI-kompetens 2016–2026). Relaterat: SkillSpan (Zhang m.fl., NAACL 2022). Egen annotering av spann.
- **Grönmålning i hållbarhetsrapporter (L2):** klassificera klimatpåståenden som konkreta vs. vaga åtaganden. Relaterat: ClimateBERT (Webersinke m.fl.), Bingler m.fl. "cheap talk". Domänskifte mellan branscher.
- **Kundens röst, aspektbaserad sentiment (L2 + L4):** vad klagar kunder på, per aspekt (pris, service, leverans)? SemEval ABSA (Pontiki m.fl. 2014) + svenska recensioner (t.ex. Trustpilot).
- **Sammanfattning av earnings calls (L5):** extraktiv (MMR) vs. LLM, ECTSum (Mukherjee m.fl., EMNLP 2022). Annotera faktafel i siffror.
- **Syntes av intervjuer/öppna enkätsvar (L4 + L5):** klustra och sammanfatta öppna svar till teman, jämför med mänsklig kodning.

### Data för jobbannons-idén
- Bulkfiler: https://data.arbetsformedlingen.se/annonser/historiska/ (YYYY.zip = rå, berikade/ = med kompetenser). Info: gitlab.com/arbetsformedlingen/job-ads/getting-started-code-examples/historical-ads-info
- Ca 600–800 MB komprimerat per år → strömma och sampla (t.ex. 5 000 annonser/år).
- API: Historical Ads (JobTech), CC0, ingen nyckel.
- Berikade filer har automatiskt extraherade kompetenser = färdig baslinje att jämföra mot.
- Ta bort kontaktuppgifter (namn, mejl, telefon) direkt.

## Idébank (runda 3) – utvecklad, alla med väg till A
Gemensamt för A: 3–5 seeds, bootstrap-KI, signifikanstest, 5–8 artiklar.

### Klassificering (L2)
1. **Fuskar NLI-modeller?** NLI = avgöra om mening B följer av mening A ("Hunden sover" → "Ett djur vilar": ja). Forskning har visat att modeller ofta klarar uppgiften genom att bara läsa B – ord som "inte" eller "aldrig" avslöjar svaret. Du replikerar det på engelska data och testar om samma genvägar finns i svensk data. Du får veta: hur mycket av "språkförståelsen" som är mönsterigenkänning.
2. **Spoilerdetektion.** Goodreads-recensioner där varje mening är märkt som spoiler eller inte. Tränar du på bokrecensioner – klarar modellen film eller spel? Du annoterar några hundra spel-/filmrecensioner själv. Du får veta: om "spoiler" är ett allmänt språkmönster eller genrespecifikt.
3. **Vem skrev texten?** Klassiska svenska författare från Litteraturbanken. Stilometri (frekvens av småord som "och", "att") mot BERT. Knepet: skiljer modellen på stil eller bara på vad böckerna handlar om? Testa på texter med annat ämne/genre av samma författare.
4. **Faktagranskaren som fuskar.** LIAR: 12 000 påståenden från amerikanska politiker, bedömda från "sant" till "byxorna brinner". Modeller blir bättre med metadata om talaren – men lär de sig då bara att "politiker X ljuger ofta"? Ablation: med/utan talare, parti, ämne. Du får veta: om modellen bedömer påståendet eller personen.
5. **Lura sentimentmodellen.** Ändra så lite som möjligt i en recension så att den blir negativ i stället för positiv ("fantastisk" → "tråkig"). Klarar modellen det, eller hänger den upp sig på irrelevanta ord som skådespelarnamn? Replikera på IMDb, skriv egna svenska exempel. Du får veta: hur sköra modellerna är.
6. **Sarkasm över domäner.** Två dataset: satiriska nyhetsrubriker (The Onion) och Reddit-kommentarer märkta /s. Fungerar en modell från den ena på den andra? Felanalys: vilken sorts sarkasm missas?
7. **Vad gör en text lättläst?** 8 Sidor (lättlästa nyheter) jämfört med vanliga nyheter om samma händelser. Klassificera och analysera vilka drag som avgör: meningslängd, ordval, struktur. Du får veta: om lättläst handlar om korta meningar eller något mer.

### Sökning (L1)
8. **Egen svensk sökmotor.** Välj en samling (t.ex. svenska Wikipedia-artiklar om ett område) och skriv 50 frågor själv. Jämför klassisk ordsökning (BM25), semantisk sökning (embeddings) och en kombination. Du bedömer själv vilka träffar som är relevanta. Du får veta: vilken metod vinner för vilka typer av frågor (fakta, vaga, namn).
9. **Missar semantisk sökning namn?** Embedding-sökning är bra på mening men dålig på sällsynta namn ("Vem grundade Tetra Pak?"). Replikera en känd studie på svenska. Du får veta: när den gamla ordsökningen fortfarande slår AI-sökningen.

### Extraktion (L3)
10. **Hur åldras en NER-modell?** En modell som hittar namn i text, tränad på äldre data – känner den igen "ChatGPT", "Covid" eller nya politiker? Testa på text från olika år. Du får veta: hur snabbt modeller blir inaktuella.
11. **Receptparsning.** Ur "2 dl vetemjöl, siktat" extrahera mängd=2, enhet=dl, ingrediens=vetemjöl. Ett stort receptdataset finns, du annoterar ett testset. Jämför regler, NER-modell och LLM. Konkret och lätt att visualisera.

### Klustring/topics (L4)
12. **ML-forskningens historia på arXiv.** Hitta automatiskt vilka ämnen som växt och dött 2015–2025 (CNN → transformers → LLM:er). Du testar själv om topics är begripliga (ordinkräktartest). Du får veta: om topic-modeller hittar samma trender som en människa ser.
13. **Hur stabila är topic-modeller?** Kör samma modell 10 gånger med olika slump – får du samma ämnen? Ofta inte. Du mäter hur mycket och jämför LDA och BERTopic.

### Sammanfattning/LLM (L5)
14. **Kan en LLM bedöma sammanfattningar?** SummEval har sammanfattningar som människor redan betygsatt. Låt en LLM betygsätta samma och jämför. Testa: ändras betyget om du byter ordning eller formulering i prompten? Du får veta: om LLM-som-domare går att lita på.
15. **Tar sammanfattarna bara början?** Nyhetsartiklar har det viktigaste först, så "ta de tre första meningarna" är svårslaget. Blanda meningsordningen – kollapsar modellerna? Du får veta: om de förstår innehåll eller bara position.
16. **Hittar LLM:er på?** Du läser 150–200 sammanfattningar från Gemma och märker faktafel (fel siffra, fel person, påhittat). Mäter ROUGE de felen? Du får veta: hur ofta LLM:er hittar på, och om standardmåttet märker det.
17. **Har Gemma redan sett facit?** Om modellen tränats på CNN/DM är labbens resultat missvisande. Ge den första halvan av en artikel – fortsätter den ordagrant? Jämför med artiklar publicerade efter modellens träningsdatum. Du får veta: om utvärderingen i Lab 5 egentligen är rättvis.
18. **Känns AI-text igen?** Generera text med 2–3 LLM:er, träna en detektor på en, testa på de andra. Du får veta: om AI-detektorer fungerar i verkligheten.

## Fördjupning: favoriter 14 och 18

### 14. LLM som domare (SummEval)
- RQ: Hur väl stämmer en öppen LLM:s betyg överens med människors, och hur robust är det mot promptordning/formulering/skala?
- Data: SummEval (Fabbri m.fl. 2021): CNN/DM-sammanfattningar med expertbetyg 1–5 på koherens, konsistens, flyt, relevans.
- Metod: reimpl. G-Eval (Liu m.fl. 2023) med Gemma (Lab 5); baslinjer ROUGE/BERTScore; Spearman/Kendall mot människor.
- Analyser: positionsbias, promptvarians, självpreferens (betygsätter modellen sina egna sammanfattningar högre?), felanalys.
- Relaterat: Zheng m.fl. 2023 (MT-Bench), Wang m.fl. 2023 (not fair evaluators), Panickssery m.fl. 2024 (self-preference).
- Risk: GPU-tid; inga egna annoteringar → A på setup via reimplementering.

### 18. Upptäckt av AI-genererad svensk text
- RQ: Generaliserar detektorer för svensk AI-text till nya generatorer och genrer?
- Data: mänsklig svensk text (riksdagsanföranden från Lab 2, Wikipedia, nyheter) + egna generationer från 2–3 öppna LLM:er (samma början, modellen fortsätter).
- Metod: TF-IDF+LR, finjusterad svensk BERT, zero-shot (reimpl. Fast-DetectGPT / Binoculars).
- Analyser: generator × genre-matris, textlängd, parafraseringsattack, felanalys.
- Relaterat: DetectGPT (Mitchell m.fl. 2023), Fast-DetectGPT (Bao m.fl. 2024), Binoculars (Hans m.fl. 2024), M4 (Wang m.fl. 2024), RAID (Dugan m.fl. 2024), Liang m.fl. 2023 (bias mot icke-modersmålstalare).
- Risk: snabbt fält; lätt att få läckage (längd, formatering) – kontrollera.
