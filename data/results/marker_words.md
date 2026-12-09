# Marker words (log-odds ratio, Monroe et al. 2008), train split
% AI / % human = share of texts that contain the word.

Labels (pooled lists only; assigned by Claude 9 Dec after reading the words in context with show_word.py — review before use):
voice = who speaks (pronouns) · llm-style = formulaic/evaluative wording typical of the generators · spoken = spoken-language markers, hedges, intensifiers ·
genre = conventions of the debate or abstract genre (procedure, addressing, fixed phrases, word-form preference) · spelling = same word spelled differently ·
function = grammatical words with small % difference · tense = verb tense/aspect · specificity = concrete numbers and dates · prompt = caused by the prompt wording · topic = subject matter

## riksdag – human vs gemini gemma mistral – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| vi | +17.4 | 100 | 92 | voice |
| en | +15.6 | 100 | 96 | function |
| måste | +12.5 | 94 | 49 | llm-style |
| vår | +11.4 | 76 | 25 | voice |
| våra | +8.6 | 65 | 28 | voice |
| där | +8.5 | 84 | 55 | llm-style |
| för | +8.3 | 100 | 99 | function |
| idag | +7.4 | 52 | 0 | spelling |
| och | +7.3 | 100 | 100 | function |
| handlar | +7.1 | 77 | 33 | llm-style |
| säkerställa | +6.9 | 47 | 4 | llm-style |
| se | +6.9 | 74 | 34 | llm-style |
| oss | +6.5 | 65 | 27 | voice |
| kräver | +6.3 | 47 | 6 | llm-style |
| skapa | +6.3 | 43 | 10 | llm-style |
| samhälle | +6.2 | 42 | 8 | llm-style |
| tack | +6.0 | 77 | 15 | genre |
| vårt | +5.9 | 57 | 21 | voice |
| framtid | +5.8 | 34 | 3 | llm-style |
| de | +5.6 | 94 | 91 | function |

## riksdag – human vs gemini gemma mistral – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| jag | -22.8 | 51 | 96 | voice |
| man | -22.6 | 20 | 82 | voice |
| tycker | -12.7 | 1 | 38 | spoken |
| regeringen | -12.0 | 17 | 55 | genre |
| i | -11.7 | 99 | 100 | function |
| det | -11.6 | 100 | 100 | function |
| var | -11.4 | 15 | 54 | tense |
| väldigt | -11.3 | 0 | 33 | spoken |
| statsrådet | -10.8 | 0 | 17 | genre |
| ministern | -10.2 | 0 | 19 | genre |
| skulle | -10.2 | 13 | 48 | tense |
| har | -9.9 | 91 | 98 | function |
| lite | -9.7 | 1 | 27 | spoken |
| hade | -9.6 | 1 | 25 | tense |
| alltså | -9.6 | 0 | 27 | spoken |
| även | -9.5 | 14 | 49 | function |
| bra | -9.2 | 7 | 39 | spoken |
| mycket | -8.9 | 15 | 47 | spoken |
| bifall | -8.9 | 1 | 33 | genre |
| år | -8.9 | 10 | 39 | specificity |

## riksdag – human vs gemini – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| vi | +12.6 | 100 | 92 |  |
| och | +10.0 | 100 | 100 |  |
| måste | +9.5 | 88 | 49 |  |
| oss | +8.4 | 76 | 27 |  |
| våra | +8.3 | 64 | 28 |  |
| för | +8.0 | 100 | 99 |  |
| vår | +7.5 | 65 | 25 |  |
| handlar | +7.5 | 80 | 33 |  |
| krävs | +7.3 | 52 | 8 |  |
| låt | +7.3 | 55 | 7 |  |
| tack | +7.2 | 87 | 15 |  |
| samhälle | +6.4 | 40 | 8 |  |
| trygghet | +6.4 | 37 | 5 |  |
| ordet | +6.3 | 38 | 1 |  |
| sätter | +6.0 | 39 | 4 |  |
| värna | +5.7 | 39 | 5 |  |
| där | +5.7 | 78 | 55 |  |
| grundläggande | +5.6 | 45 | 8 |  |
| säkerställa | +5.5 | 36 | 4 |  |
| ett | +5.5 | 98 | 93 |  |

## riksdag – human vs gemini – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| jag | -20.6 | 21 | 96 |  |
| man | -15.6 | 27 | 82 |  |
| regeringen | -9.2 | 17 | 55 |  |
| tycker | -8.8 | 0 | 38 |  |
| skulle | -8.5 | 11 | 48 |  |
| det | -8.3 | 100 | 100 |  |
| var | -8.2 | 18 | 54 |  |
| här | -7.8 | 37 | 64 |  |
| finns | -7.8 | 30 | 67 |  |
| detta | -7.8 | 55 | 76 |  |
| väldigt | -7.6 | 1 | 33 |  |
| även | -7.4 | 14 | 49 |  |
| statsrådet | -7.4 | 0 | 17 |  |
| har | -7.1 | 93 | 98 |  |
| bra | -7.0 | 6 | 39 |  |
| ministern | -7.0 | 0 | 19 |  |
| alltså | -6.5 | 1 | 27 |  |
| lite | -6.5 | 2 | 27 |  |
| hade | -6.4 | 2 | 25 |  |
| vad | -6.4 | 22 | 51 |  |

## riksdag – human vs gemma – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| en | +23.4 | 100 | 96 |  |
| vi | +22.6 | 100 | 92 |  |
| vår | +18.2 | 89 | 25 |  |
| där | +14.0 | 96 | 55 |  |
| som | +12.5 | 100 | 100 |  |
| måste | +12.1 | 96 | 49 |  |
| våra | +11.8 | 70 | 28 |  |
| de | +10.7 | 97 | 91 |  |
| idag | +9.5 | 74 | 0 |  |
| se | +9.4 | 85 | 34 |  |
| handlar | +9.3 | 86 | 33 |  |
| skapa | +8.8 | 57 | 10 |  |
| vill | +8.8 | 85 | 68 |  |
| tala | +7.8 | 59 | 4 |  |
| kräver | +7.6 | 53 | 6 |  |
| gemensamma | +7.6 | 43 | 6 |  |
| vårt | +7.6 | 67 | 21 |  |
| för | +7.6 | 100 | 99 |  |
| framtid | +7.5 | 42 | 3 |  |
| säkerställa | +7.5 | 48 | 4 |  |

## riksdag – human vs gemma – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| jag | -16.7 | 64 | 96 |  |
| man | -16.2 | 19 | 82 |  |
| har | -11.8 | 87 | 98 |  |
| i | -11.4 | 100 | 100 |  |
| detta | -10.7 | 31 | 76 |  |
| regeringen | -10.4 | 10 | 55 |  |
| skulle | -9.7 | 5 | 48 |  |
| var | -9.0 | 12 | 54 |  |
| kommer | -8.9 | 18 | 59 |  |
| tycker | -8.6 | 1 | 38 |  |
| det | -8.6 | 100 | 100 |  |
| år | -8.6 | 1 | 39 |  |
| många | -8.6 | 8 | 51 |  |
| herr | -8.3 | 1 | 33 |  |
| även | -8.2 | 8 | 49 |  |
| dag | -7.8 | 8 | 46 |  |
| väldigt | -7.8 | 0 | 33 |  |
| här | -7.7 | 39 | 64 |  |
| nu | -7.7 | 24 | 59 |  |
| finns | -7.6 | 29 | 67 |  |

## riksdag – human vs mistral – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| vi | +17.8 | 100 | 92 |  |
| måste | +17.5 | 97 | 49 |  |
| en | +17.4 | 100 | 96 |  |
| idag | +10.7 | 72 | 0 |  |
| vår | +9.6 | 73 | 25 |  |
| säkerställa | +9.6 | 57 | 4 |  |
| för | +8.9 | 100 | 99 |  |
| se | +8.8 | 80 | 34 |  |
| skapa | +8.6 | 58 | 10 |  |
| fråga | +8.6 | 75 | 35 |  |
| bara | +8.5 | 80 | 36 |  |
| och | +8.3 | 100 | 100 |  |
| kräver | +8.2 | 58 | 6 |  |
| arbeta | +8.1 | 59 | 7 |  |
| tack | +7.7 | 98 | 15 |  |
| ansvar | +7.7 | 55 | 13 |  |
| våra | +7.4 | 60 | 28 |  |
| framtid | +7.4 | 39 | 3 |  |
| hållbar | +7.2 | 34 | 2 |  |
| samhälle | +7.0 | 40 | 8 |  |

## riksdag – human vs mistral – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| man | -17.8 | 13 | 82 |  |
| jag | -15.2 | 68 | 96 |  |
| i | -15.2 | 97 | 100 |  |
| det | -14.7 | 99 | 100 |  |
| så | -9.3 | 32 | 74 |  |
| var | -8.7 | 15 | 54 |  |
| tycker | -8.7 | 1 | 38 |  |
| fru | -8.7 | 20 | 68 |  |
| då | -8.5 | 6 | 48 |  |
| regeringen | -8.1 | 22 | 55 |  |
| mycket | -8.0 | 10 | 47 |  |
| väldigt | -7.9 | 0 | 33 |  |
| dag | -7.7 | 8 | 46 |  |
| ska | -7.6 | 61 | 85 |  |
| nu | -7.6 | 29 | 59 |  |
| har | -7.5 | 92 | 98 |  |
| statsrådet | -7.5 | 0 | 17 |  |
| ministern | -7.0 | 0 | 19 |  |
| lite | -6.9 | 1 | 27 |  |
| vad | -6.9 | 17 | 51 |  |

## abstract – human vs gemini gemma mistral – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| hur | +9.7 | 90 | 67 | llm-style |
| och | +9.0 | 100 | 99 | function |
| resultaten | +8.4 | 74 | 10 | genre |
| undersöker | +8.3 | 73 | 5 | llm-style |
| uppsats | +7.8 | 68 | 6 | prompt |
| genom | +6.9 | 84 | 45 | llm-style |
| bidrar | +6.9 | 52 | 7 | llm-style |
| fokus | +6.2 | 50 | 11 | llm-style |
| belyser | +5.9 | 39 | 4 | llm-style |
| utmaningar | +5.6 | 33 | 4 | llm-style |
| ofta | +5.6 | 36 | 9 | llm-style |
| påverkar | +5.6 | 50 | 18 | llm-style |
| för | +5.5 | 98 | 94 | function |
| uppsatsen | +5.4 | 39 | 7 | prompt |
| vikten | +5.4 | 34 | 4 | llm-style |
| studien | +5.0 | 82 | 50 | llm-style |
| särskilt | +5.0 | 32 | 5 | llm-style |
| pedagogiska | +4.9 | 19 | 2 | topic |
| såsom | +4.9 | 29 | 6 | llm-style |
| behovet | +4.7 | 21 | 2 | llm-style |

## abstract – human vs gemini gemma mistral – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| har | -10.6 | 40 | 82 | tense |
| vi | -10.5 | 1 | 19 | voice |
| det | -9.5 | 50 | 85 | function |
| var | -9.5 | 8 | 41 | tense |
| i | -8.7 | 95 | 97 | function |
| två | -7.9 | 4 | 29 | specificity |
| jag | -7.4 | 0 | 9 | voice |
| detta | -6.9 | 17 | 44 | function |
| visade | -6.7 | 2 | 22 | tense |
| vad | -6.6 | 6 | 29 | function |
| sedan | -6.4 | 0 | 17 | function |
| resultat | -6.4 | 8 | 33 | genre |
| hade | -6.1 | 0 | 13 | tense |
| tre | -6.1 | 5 | 23 | specificity |
| resultatet | -6.0 | 22 | 52 | genre |
| kunna | -5.9 | 7 | 29 | function |
| då | -5.9 | 4 | 22 | function |
| kommer | -5.9 | 1 | 14 | tense |
| sig | -5.8 | 23 | 46 | function |
| så | -5.8 | 2 | 17 | spoken |

## abstract – human vs gemini – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| uppsats | +8.1 | 70 | 6 |  |
| och | +7.4 | 100 | 99 |  |
| slutsatsen | +7.4 | 67 | 9 |  |
| undersöker | +7.1 | 55 | 5 |  |
| indikerar | +6.4 | 38 | 1 |  |
| ofta | +6.3 | 45 | 9 |  |
| resultaten | +5.7 | 46 | 10 |  |
| utmaningar | +5.6 | 32 | 4 |  |
| avgörande | +5.4 | 34 | 4 |  |
| för | +4.9 | 99 | 94 |  |
| särskilt | +4.8 | 31 | 5 |  |
| bidrar | +4.8 | 35 | 7 |  |
| fokus | +4.7 | 39 | 11 |  |
| uppsatsen | +4.6 | 39 | 7 |  |
| pedagogiska | +4.6 | 20 | 2 |  |
| krav | +4.6 | 26 | 7 |  |
| verksamma | +4.5 | 27 | 4 |  |
| belyser | +4.5 | 25 | 4 |  |
| central | +4.0 | 19 | 2 |  |
| traditionella | +4.0 | 17 | 2 |  |

## abstract – human vs gemini – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| de | -7.4 | 52 | 77 |  |
| vi | -7.2 | 0 | 19 |  |
| två | -5.7 | 5 | 29 |  |
| i | -5.5 | 98 | 97 |  |
| då | -5.1 | 1 | 22 |  |
| jag | -5.1 | 0 | 9 |  |
| var | -5.1 | 17 | 41 |  |
| vad | -5.0 | 6 | 29 |  |
| olika | -5.0 | 27 | 50 |  |
| sig | -4.8 | 25 | 46 |  |
| inte | -4.6 | 19 | 43 |  |
| resultat | -4.6 | 11 | 33 |  |
| visade | -4.5 | 3 | 22 |  |
| vara | -4.4 | 12 | 34 |  |
| hade | -4.3 | 0 | 13 |  |
| kunna | -4.3 | 9 | 29 |  |
| sedan | -4.2 | 1 | 17 |  |
| här | -4.1 | 0 | 12 |  |
| detta | -4.1 | 27 | 44 |  |
| man | -4.1 | 1 | 11 |  |

## abstract – human vs gemma – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| hur | +13.2 | 94 | 67 |  |
| genom | +10.4 | 100 | 45 |  |
| resultaten | +9.7 | 89 | 10 |  |
| undersöker | +8.7 | 72 | 5 |  |
| påverkar | +8.4 | 71 | 18 |  |
| uppsats | +8.3 | 72 | 6 |  |
| fokus | +8.2 | 69 | 11 |  |
| bidrar | +8.2 | 62 | 7 |  |
| specifika | +7.5 | 41 | 3 |  |
| belyser | +7.3 | 51 | 4 |  |
| och | +7.3 | 100 | 99 |  |
| pedagogiska | +7.0 | 28 | 2 |  |
| studien | +6.7 | 91 | 50 |  |
| en | +6.5 | 99 | 93 |  |
| djupare | +6.5 | 39 | 2 |  |
| belysa | +6.4 | 47 | 9 |  |
| identifiera | +6.4 | 37 | 3 |  |
| mellan | +6.3 | 66 | 29 |  |
| uppsatsen | +6.3 | 47 | 7 |  |
| analysera | +6.3 | 46 | 6 |  |

## abstract – human vs gemma – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| har | -12.3 | 23 | 82 |  |
| i | -9.5 | 95 | 97 |  |
| det | -8.6 | 53 | 85 |  |
| var | -8.6 | 2 | 41 |  |
| resultatet | -8.0 | 4 | 52 |  |
| vi | -6.9 | 1 | 19 |  |
| detta | -6.8 | 10 | 44 |  |
| resultat | -6.3 | 2 | 33 |  |
| syfte | -5.9 | 1 | 31 |  |
| visade | -5.6 | 0 | 22 |  |
| två | -5.6 | 5 | 29 |  |
| tre | -5.4 | 1 | 23 |  |
| utifrån | -5.3 | 5 | 29 |  |
| olika | -5.3 | 21 | 50 |  |
| sig | -5.3 | 19 | 46 |  |
| studiens | -5.1 | 1 | 19 |  |
| samt | -5.0 | 42 | 63 |  |
| jag | -4.9 | 0 | 9 |  |
| ska | -4.7 | 8 | 24 |  |
| är | -4.6 | 89 | 90 |  |

## abstract – human vs mistral – towards AI

| word | z | % AI | % human | label |
|---|---|---|---|---|
| hur | +11.1 | 93 | 67 |  |
| undersöker | +10.7 | 91 | 5 |  |
| resultaten | +10.6 | 87 | 10 |  |
| och | +10.5 | 100 | 99 |  |
| bidrar | +8.5 | 58 | 7 |  |
| uppsats | +8.3 | 61 | 6 |  |
| vikten | +7.0 | 43 | 4 |  |
| utmaningar | +6.9 | 36 | 4 |  |
| belyser | +6.8 | 40 | 4 |  |
| kan | +6.5 | 84 | 63 |  |
| såsom | +6.4 | 37 | 6 |  |
| behovet | +6.3 | 29 | 2 |  |
| främja | +6.1 | 34 | 5 |  |
| särskilt | +6.1 | 35 | 5 |  |
| genom | +6.0 | 81 | 45 |  |
| strategier | +6.0 | 27 | 3 |  |
| förbättra | +5.9 | 28 | 4 |  |
| för | +5.8 | 97 | 94 |  |
| analyseras | +5.8 | 32 | 4 |  |
| fokus | +5.7 | 43 | 11 |  |

## abstract – human vs mistral – towards human

| word | z | % AI | % human | label |
|---|---|---|---|---|
| det | -11.8 | 21 | 85 |  |
| har | -10.6 | 27 | 82 |  |
| var | -7.1 | 4 | 41 |  |
| resultatet | -7.0 | 5 | 52 |  |
| i | -6.9 | 93 | 97 |  |
| vi | -6.6 | 0 | 19 |  |
| de | -6.3 | 45 | 77 |  |
| är | -5.9 | 74 | 90 |  |
| den | -5.9 | 29 | 67 |  |
| syftet | -5.7 | 12 | 61 |  |
| undersöka | -5.5 | 5 | 42 |  |
| två | -5.4 | 3 | 29 |  |
| ett | -5.3 | 46 | 77 |  |
| vad | -5.0 | 3 | 29 |  |
| detta | -5.0 | 16 | 44 |  |
| ska | -4.7 | 5 | 24 |  |
| få | -4.7 | 2 | 23 |  |
| jag | -4.5 | 0 | 9 |  |
| kunna | -4.4 | 5 | 29 |  |
| så | -4.4 | 0 | 17 |  |
