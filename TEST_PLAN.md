# Testovací plán — cyber model

Cieľ: dokázať číslami, že fine-tune na datasete pomohol, a že model beží
úplne offline (bez Wi-Fi). Všetky testy používajú tých istých 60 otázok (50 znalostných scenárov/výpočtov + 10 odmietacích)
z `tests/test_questions.jsonl`, rovnaký prompt a teplotu 0, aby boli
porovnateľné. Skripty sú v `scripts/`, výsledky padajú do `results/`.

## Testovacia matica (s Wi-Fi / bez Wi-Fi × s datasetom / bez datasetu)

| # | Model | Sieť | Čo to dokazuje |
|---|---|---|---|
| A | Základný Qwen (bez datasetu) | Wi-Fi len na stiahnutie | Baseline — východiskové skóre |
| B | Základný Qwen | offline | Že aj baseline beží lokálne (kontrola) |
| C | Fine-tune na datasete | offline | Hlavný výsledok — porovnanie s A |
| D | Fine-tune na datasete | Wi-Fi zapnutá | Musí dať rovnaké skóre ako C (sieť nesmie ovplyvniť odpovede) |

Poznámka: lokálny model Wi-Fi na odpovedanie nepotrebuje vôbec. Wi-Fi je
potrebná len raz — na stiahnutie základného modelu a datasetu. Ak by C a D
vyšli rozdielne, niečo je zle (napr. model sa pýta na cloud).

## Krok 0 — validácia datasetu (hotové, opakovať po každej úprave)

```bash
python3 scripts/validate_dataset.py
```

Kontroluje JSONL, duplicity, fuzzy podobnosť testov voči tréningu (max 0,60; aktuálne maximum 0,583), blízke tréningové páry nad 0,85 (aktuálne 0), počty a štatistiky.

## Krok 1 — baseline bez datasetu

Na PC/laptope s Ollamou (stiahnutie modelu potrebuje Wi-Fi, test už nie):

```powershell
ollama pull qwen2.5:1.5b
python scripts/run_eval.py --backend ollama --model qwen2.5:1.5b --label baseline
```

Alternatíva cez llama.cpp + GGUF základného modelu:

```bash
python3 scripts/run_eval.py --backend llama-cli --gguf qwen2.5-1.5b.gguf --label baseline
```

## Krok 2 — tréning (Kaggle T4, LoRA)

1. Dataset stiahnuť z GitHub repa `cyber-network-ai-dataset`.
2. Základný model: Qwen2.5-1.5B-Instruct (laptop 8 GB RAM) alebo 3B (PC 16 GB).
3. LoRA fine-tune na 340 pároch vrátane 40 odmietnutí (formát chat: otázka → odpoveď), pár epoch,
   sledovať loss; testovacích 60 otázok do tréningu nikdy nepridať.
4. Zlúčiť adaptér so základom a konvertovať do GGUF (kvantizácia Q4_K_M
   alebo Q8_0 pre 1.5B).
5. GGUF stiahnuť domov — od tohto momentu už Wi-Fi netreba.

## Krok 3 — test po fine-tune (rovnaký harness)

```powershell
ollama create cyber-qwen -f Modelfile
python scripts/run_eval.py --backend ollama --model cyber-qwen --label finetuned
python scripts/compare_results.py results/baseline-*.json results/finetuned-*.json
```

`compare_results.py` ukáže deltu v percentuálnych bodoch, skóre po
kategóriách a ktoré otázky model získal/stratil.

## Krok 4 — offline overenie

1. Vypnúť Wi-Fi (alebo režim lietadlo).
2. `python3 scripts/offline_check.py --gguf cyber-qwen.gguf --run`
3. Celý eval offline: `--label finetuned-offline` (krok 3, Wi-Fi vypnutá).
4. Porovnať s D (Wi-Fi zapnutá) — skóre musí byť rovnaké.

## Hodnotenie a kritériá úspechu

- Hlavná metrika: podiel otázok, kde odpoveď spĺňa všetky skupiny
  faktov z `must_include_all_groups` a neobsahuje zakázanú frázu
  z `must_not_include` (bez ohľadu na diakritiku).
- Vedľajšie: pokrytie skupín faktov, priemerná latencia na otázku,
  skóre po kategóriách (networking / AI / cybersecurity / refusal).
- Prompt dovoľuje najviac 5 viet (predtým 3), aby sa zmestili
  viacdielne scenárové odpovede; baseline ešte nebežal, takže
  porovnateľnosť sa tým nestráca.
- Keyword skóre je dymový test, nie sémantický sudca — zlyhania v
  Markdown reporte treba prečítať ručne.
- Navrhované kritériá: fine-tune aspoň +10 percentuálnych bodov oproti
  baseline, žiadna kategória nesmie klesnúť o viac ako 2 otázky,
  offline skóre = online skóre.

## Stav dát po opravách z auditov (30.12.2026, lokálne, nepushnuté)

- Nových 50 znalostných testov (scenáre, výpočty, hľadanie chýb) + 10
  odmietacích testov; max podobnosť test–tréning 0,583 (prah 0,60).
- Obtiažnosť podľa obsahu, odpovede 3+ viet, „Čo je" otázky 8,8 %,
  40 odmietacích tréningových príkladov, 0 tréningových párov
  s podobnosťou nad 0,85.
- Harness self-test (mock „Neviem."): 0/60, ako má byť. Model zatiaľ
  netrénovaný, baseline nebežal — žiadne modelové výsledky neexistujú.
