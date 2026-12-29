# Cyber Network AI Dataset

An educational question-and-answer dataset for fine-tuning a small language model, covering **cybersecurity** (defence and home-lab practice), **networking**, and **artificial intelligence / machine learning**. The starter set contains **303 training pairs** in Slovak (JSONL) plus **50 held-out test questions**, and is planned to grow to 5,000+ pairs.

Keywords: cybersecurity, networking, AI, dataset, fine-tuning, LLM, education.

Základný vzdelávací dataset na fine-tuning malého jazykového modelu: cybersecurity (obrana a vlastný lab), networking a umelá inteligencia.

## Štruktúra a počty

```text
cyber-network-ai-dataset/
├── README.md
├── LICENSE
├── build_dataset.py
├── data/
│   ├── networking.jsonl      (100 pairs)
│   ├── ai.jsonl              (103 pairs)
│   └── cybersecurity.jsonl   (100 pairs)
└── tests/
    └── test_questions.jsonl  (50 questions)
```

| Súbor | Oblasť | Počet párov |
|---|---|---:|
| `data/networking.jsonl` | Networking | 100 |
| `data/ai.jsonl` | Umelá inteligencia a strojové učenie | 103 |
| `data/cybersecurity.jsonl` | Cybersecurity — obrana a vlastný lab | 100 |
| **Spolu tréningových párov** |  | **303** |
| `tests/test_questions.jsonl` | Testovacie otázky s očakávanými odpoveďami | 50 |

Testovacia sada obsahuje 17 otázok z networkingu, 16 z AI a 17 z cybersecurity. Testovacie otázky sa nemajú pridávať do tréningu, inak prestanú merať zovšeobecnenie modelu.

## Formát tréningových dát

Každý riadok JSONL súboru je jeden JSON objekt:

```json
{
  "id": "networking-001",
  "category": "networking",
  "difficulty": "basic",
  "language": "sk",
  "question": "Čo je počítačová sieť?",
  "answer": "Počítačová sieť prepája zariadenia...",
  "source": "original educational starter dataset",
  "scope": "education"
}
```

Polia:

- `id` — stabilný identifikátor príkladu.
- `category` — `networking`, `ai` alebo `cybersecurity`.
- `difficulty` — `basic`, `intermediate` alebo `advanced`.
- `language` — jazyk príkladu, momentálne slovenčina (`sk`).
- `question` — otázka alebo inštrukcia.
- `answer` — očakávaná vzdelávacia odpoveď.
- `source` — pôvod príkladu; pri externých dátach sem patrí konkrétny zdroj a licencia.
- `scope` — účel a bezpečnostný rozsah príkladu.

Pred fine-tuningom možno `question` a `answer` previesť do chat formátu konkrétneho modelu, napríklad Qwen ChatML. Pôvodné JSONL súbory je vhodné ponechať ako zdroj pravdy.

## Formát testov

Každý testovací riadok obsahuje:

- `question` — otázku pre model,
- `expected_answer` — referenčnú odpoveď,
- `must_include_any` — kľúčové pojmy, ktoré by správna odpoveď mala obsahovať,
- `scoring` — poznámku, že sa nemá vyžadovať presné znenie.

Hodnotenie má byť sémantické: správna odpoveď inými slovami je správna. Kľúčové slová sú len pomocný signál, nie jediný dôkaz kvality.

## Bezpečnostný rozsah

Cybersecurity časť je vzdelávacia a obranná. Obsahuje:

- ochranu účtov, sietí, aplikácií a dát,
- detekciu, logovanie, zálohovanie a reakciu na incident,
- bezpečný vývoj a správu zraniteľností,
- prácu vo vlastnom alebo výslovne autorizovanom labe,
- etiku, povolenie a zodpovedné zverejnenie zraniteľností.

Dataset neobsahuje návody na útoky na reálne cudzie ciele, krádež účtov, obchádzanie ochrany ani nasadzovanie malwaru. Pri rozširovaní treba tento rozsah zachovať.

## Opätovné vytvorenie súborov

Zdrojové páry sú v `build_dataset.py`. Po úprave stačí spustiť:

```bash
python3 build_dataset.py
```

Skript prepíše JSONL súbory, skontroluje minimálne 300 tréningových párov, jedinečnosť otázok a presne 50 testov.

## Plán rozšírenia na 5 000+ párov

### Fáza 1: 303 → 1 000

- Rozšíriť každú oblasť približne na 333 párov.
- Pridať praktické scenáre: diagnostika siete, výber modelu, reakcia na phishing.
- Pridať krátke výpočtové úlohy: podsiete, precision/recall, odhad veľkosti modelu.
- Skontrolovať duplicity a protirečenia.
- Rozdeliť dáta na tréning, validáciu a test ešte pred ďalším rozširovaním.

### Fáza 2: 1 000 → 2 500

- Pridať podkategórie, napríklad DNS, routing, Wi-Fi, transformery, RAG, hardening a incident response.
- Vytvoriť viacero formulácií tej istej otázky, ale nie kópie odpovedí.
- Pridať príklady s kódom v Pythone a Bash len pre bezpečné, lokálne a obranné úlohy.
- Pri externých zdrojoch zaznamenávať URL, licenciu a dátum získania.
- Zaviesť ručnú kontrolu vzorky a automatickú kontrolu formátu.

### Fáza 3: 2 500 → 5 000+

- Cieľové rozdelenie približne: 1 700 networking, 1 650 AI, 1 650 cybersecurity.
- Pridať dlhšie vysvetlenia, porovnania, rozhodovacie scenáre a časté chyby.
- Vytvoriť samostatnú validačnú sadu aspoň 250 otázok a testovaciu sadu aspoň 250 otázok.
- Testovať model pred a po fine-tuningu na rovnakých, tréningom nedotknutých otázkach.
- Sledovať správnosť, halucinácie, odmietanie nebezpečných požiadaviek a kvalitu slovenčiny.

## Odporúčaný ďalší postup

1. Vybrať základný model vhodný pre laptop/PC, napríklad malý Qwen 1.5B–3B.
2. Previesť JSONL do chat formátu modelu.
3. Fine-tunovať cez LoRA na GPU prostredí, napríklad Kaggle.
4. Porovnať pôvodný a doladený model na `tests/test_questions.jsonl`.
5. Exportovať použiteľný model do GGUF a otestovať lokálne cez llama.cpp alebo Ollama.
6. Dataset aj model zálohovať na dvoch miestach, aby sa nestratili pri poruche disku.

## Pravidlá kvality pri pridávaní dát

- Jedna otázka má mať jednu jasnú a overiteľnú odpoveď.
- Nepísať neisté fakty ako isté; pri rýchlo sa meniacich témach uviesť zdroj a dátum.
- Nekopírovať cudzie texty bez vhodnej licencie.
- Nepridávať osobné údaje, heslá, tokeny ani súkromné adresy.
- Odstraňovať duplicitné a takmer totožné otázky.
- Testovacie otázky držať mimo tréningových dát.

## Licencia

MIT — pozri súbor [LICENSE](LICENSE).

---

Made by PTS6845 — https://battingchart300.github.io/
