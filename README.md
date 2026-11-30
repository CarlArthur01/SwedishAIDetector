# SwedishAIDetector

TDDE16 Text Mining (LiU), individuellt projekt: upptäckt av AI-genererad svensk text och hur väl
detektorer generaliserar till nya generatorer och genrer. Plan: `project plan.md`.
Underlag för rapporten: `rapportanteckningar.md`.

## Struktur
- `scripts/build_human_riksdag.py`, `scripts/build_human_diva.py` – bygger de mänskliga dataseten
- `scripts/make_splits.py` – låser train/dev/test per källtext (`data/splits.json`)
- `scripts/generate.py` + `config/generation.json` – genererar AI-texter (Gemini via API, Gemma/Mistral lokalt)
- `data/human_*.jsonl` – mänskliga texter; `data/generated/` – AI-texter

## Rådata (ingår inte i repot)
- Riksdagsanföranden 2017/18–2019/20: Riksdagens öppna data, "Anföranden" (JSON) → `data/anforande-<rm>/`
- DiVA-export (svenska studentuppsatser 2018, CSV all metadata version 2) → `data/diva/`
- API-nyckel: `.env` med `GEMINI_API_KEY=...`
