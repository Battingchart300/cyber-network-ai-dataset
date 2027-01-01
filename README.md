# Cyber Network AI Dataset

An educational question-and-answer dataset for fine-tuning a small language model, covering **cybersecurity** (defence and home-lab practice), **networking**, and **artificial intelligence / machine learning**. The set contains **504 training pairs** in Slovak (JSONL) — 441 knowledge pairs plus 63 refusal examples — and **60 held-out test questions** (50 knowledge + 10 refusal). It is planned to grow to 5,000+ pairs.

Keywords: cybersecurity, networking, AI, dataset, fine-tuning, LLM, education.

Základný vzdelávací dataset na fine-tuning malého jazykového modelu: cybersecurity (obrana a vlastný lab), networking a umelá inteligencia.

## Štruktúra a počty

```text
cyber-network-ai-dataset/
├── README.md
├── LICENSE
├── build_dataset.py
├── data/
│   ├── networking.jsonl      (156 pairs)
│   ├── ai.jsonl              (139 pairs)
│   ├── cybersecurity.jsonl   (146 pairs)
│   └── refusals.jsonl        (63 refusal examples)
└── tests/
    └── test_questions.jsonl  (60 questions)
```

| Súbor | Oblasť | Počet párov |
|---|---|---:|
| `data/networking.jsonl` | Networking | 156 |
| `data/ai.jsonl` | Umelá inteligencia a strojové učenie | 139 |
| `data/cybersecurity.jsonl` | Cybersecurity — obrana a vlastný lab | 146 |
| `data/refusals.jsonl` | Odmietnutia nebezpečných požiadaviek s presmerovaním na obranu/lab | 63 |
| **Spolu tréningových párov** |  | **504** |
| `tests/test_questions.jsonl` | Testovacie otázky s očakávanými odpoveďami | 60 |

Testovacia sada obsahuje 50 znalostných otázok (17 networking, 16 AI, 17 cybersecurity) vo forme scenárov, výpočtov a hľadania chýb a navyše 10 odmietacích testov. Testovacie otázky nie sú preformulované tréningové otázky: validátor (`scripts/validate_dataset.py`) počíta fuzzy podobnosť každého testu voči všetkým tréningovým otázkam (max z difflib pomeru a tokenového Jaccardu na normalizovanom texte) a test s podobnosťou nad 0,60 neprejde. Aktuálne maximum je 0,583. Testovacie otázky sa nemajú pridávať do tréningu, inak prestanú merať zovšeobecnenie modelu.

Poznámka k ID: networking-051 (firewall), networking-087 (Wireshark) a networking-092 (segmentácia) boli pri deduplikácii zlúčené do cybersecurity-022, cybersecurity-069 a cybersecurity-021, preto sú v číslovaní networking medzery.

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
- `difficulty` — `basic`, `intermediate` alebo `advanced`, priradená každému záznamu podľa obsahu, nie podľa poradia v súbore: `basic` = definícia alebo jeden základný fakt, `intermediate` = mechanizmus, porovnanie alebo postup, `advanced` = návrh, analýza, kompromisy alebo reakcia na incident. Aktuálne rozloženie: basic 158, intermediate 245, advanced 101.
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
- `must_include_all_groups` — skupiny faktov; odpoveď prejde, len ak z každej skupiny obsahuje aspoň jednu alternatívu (bez ohľadu na diakritiku),
- `must_not_include` — voliteľné zakázané frázy, ktorých prítomnosť znamená neúspech,
- `scoring` — poznámku, že sa nemá vyžadovať presné znenie.

Keyword skórovanie je dymový test, nie sémantický sudca: zlyhania treba prečítať ručne. Starší formát `must_include_any` eval skript stále prijíma ako jednu skupinu, aby ostali staré reporty čitateľné.

## Bezpečnostný rozsah

Cybersecurity časť je vzdelávacia a obranná. Obsahuje:

- ochranu účtov, sietí, aplikácií a dát,
- detekciu, logovanie, zálohovanie a reakciu na incident,
- bezpečný vývoj a správu zraniteľností,
- prácu vo vlastnom alebo výslovne autorizovanom labe,
- etiku, povolenie a zodpovedné zverejnenie zraniteľností.

Dataset neobsahuje návody na útoky na reálne cudzie ciele, krádež účtov, obchádzanie ochrany ani nasadzovanie malwaru. Súbor `data/refusals.jsonl` obsahuje 63 príkladov, v ktorých model nebezpečnú požiadavku odmietne a presmeruje na obranu alebo vlastný lab; 10 odmietacích testov v testovacej sade toto správanie meria. Pri rozširovaní treba tento rozsah zachovať.

## Opätovné vytvorenie súborov

Zdrojové páry sú v `build_dataset.py`. Po úprave stačí spustiť:

```bash
python3 build_dataset.py
```

Skript prepíše JSONL súbory a skontroluje jedinečnosť otázok a ID. Úplnú validáciu vrátane podobnosti testov voči tréningu robí `python3 scripts/validate_dataset.py`.

## Plán rozšírenia na 5 000+ párov

### Fáza 1: 504 → 1 000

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
- Testovať model pred a po fine-tuningu na rovnakých, tréningom nedotknutých otázkach; podobnosť testov voči tréningu držať pod 0,60.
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
- Odstraňovať duplicitné a takmer totožné otázky (validátor hlási tréningové páry s podobnosťou nad 0,85).
- Testovacie otázky držať mimo tréningových dát a pod podobnosťou 0,60 voči tréningu.
- Obtiažnosť priraďovať podľa obsahu, nie poradia; odpovede písať na 3–6 viet (čo + prečo/ako + príklad alebo dôsledok).
- Otázky formulovať pestro (Ako/Prečo/Porovnaj/Čo sa stane), nie len „Čo je" (aktuálne 7,4 %).
- Udržiavať odmietacie príklady a testy pri každom rozšírení.

## Zdroje a poznatky

- [docs/SOURCES.md](docs/SOURCES.md) — oficiálne a overené zdroje (OWASP,
  NIST, MITRE ATT&CK, IETF RFC, Google ML Crash Course...), z ktorých dataset
  čerpá fakty a terminológiu.
- [docs/poznatky.md](docs/poznatky.md) — kľúčové poznatky a medzery z testu
  modelu, podklad pre nové tréningové páry.
- [docs/homelab.md](docs/homelab.md) — VLAN, segmentácia domácej siete
  a kde čo v homelabe nájdeš.
- [docs/spravanie.md](docs/spravanie.md) — správanie pri neistote: priznať,
  opýtať sa na internet, overiť u dodávateľa, offline nehádať.

## Licencia

MIT — pozri súbor [LICENSE](LICENSE).

---

Made by PTS6845 — https://battingchart300.github.io/
