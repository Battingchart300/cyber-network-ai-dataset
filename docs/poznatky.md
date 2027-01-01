# Kľúčové poznatky — medzery z testu 30.12.2026

Vlastné zhrnutia faktov, ktoré model v teste 30.12.2026 nevedel pomenovať
alebo použiť. Slúžia ako podklad pre nové tréningové páry (inými slovami
než testovacie otázky). Zdroje: SOURCES.md.

## Networking

- **Jitter (kolísanie oneskorenia)** a **strata paketov** kazia hlasové
  hovory viac než samotná šírka pásma; spolu s latenciou sú to tri parametre
  kvality linky.
- **Broadcast búrka / slučka (loop)**: dva káble medzi switchmi bez STP
  (Spanning Tree Protocol) = rámce obiehajú donekonečna, sieť zamrzne.
- **Segmentácia + firewall pravidlá**: IoT/kamery do samostatnej VLAN,
  prístup k NAS/PC zakázaný pravidlami, povolené len potrebné smery.
- **TLS certifikát**: varovanie = spojenie nie je dôveryhodne šifrované,
  môže ísť o MITM; na verejnej Wi-Fi nepokračovať do banky.
- **DNS záznamy**: A/AAAA = IP adresa, CNAME = alias na iný názov,
  MX = poštový server domény, TXT = overenia (SPF/DKIM/DMARC).
- **TCP vs UDP**: TCP = spoľahlivý prenos s potvrdeniami (súbory, web);
  UDP = rýchly bez záruky (hlas, hry, DNS).
- **MTU / fragmentácia**: cez VPN sa zmenší použiteľná veľkosť paketu;
  veľké pakety sa zahadzujú, malé stránky idú — rieši MSS clamping / nižšie MTU.
- **Wi-Fi 2,4 GHz kanály 1, 6, 11** — jediné tri, ktoré sa navzájom
  neprekrývajú; ostatné kanály sa rušia.
- **Load balancer (vyvažovač záťaže)** rozdeľuje prevádzku medzi servery
  a vyradí spadnutý server, používateľ nič nezbadá.
- **Predvolená brána musí byť v rovnakej podsieti** ako zariadenie,
  inak sa na ňu zariadenie nevie dostať.

## AI / ML

- **Preučenie (overfitting)**: tréningová presnosť vysoká, na nových
  dátach nízka. Opatrenia: viac dát, regularizácia, early stopping,
  jednoduchší model, cross-validation.
- **Data leakage (únik informácií)**: vstup obsahuje informáciu, ktorá
  v čase predpovede nebude dostupná (napr. dátum zrušenia zmluvy).
- **Precision a recall**: pri vzácnych podvodoch samotná accuracy klame;
  model hlásiaci vždy „legitímna" má recall nula.
- **Teplota (temperature)**: nízka = predvídateľné, konzistentné odpovede;
  vysoká = tvorivejšie, ale menej spoľahlivé.
- **LoRA / PEFT**: doladenie veľkého modelu na malej GPU — trénujú sa len
  malé adaptéry, základný model je zmrazený.
- **Veľkosť modelu**: parametre × bajty. 7B vo FP16 (2 B) ≈ 14 GB;
  4-bit kvantizácia (0,5 B) ≈ 3,5 GB.
- **Kontextové okno**: dlhý dokument sa nezmestí — rieši RAG (rozdelenie
  na časti + vyhľadávanie relevantných) alebo sumarizácia.
- **Loss → NaN**: prvý podozrivý je príliš vysoký learning rate;
  znížiť krok, pridať gradient clipping.
- **Validačná vs testovacia sada**: ladenie podľa testu = test prestáva
  merať; na ladenie patrí validačná sada, test až na konci.
- **Bias (skreslenie)**: model sa učí aj predsudky z historických dát.
- **Halucinácia**: model si vymyslí neexistujúcu štúdiu/autorov;
  pri dôležitých veciach overovať u zdroja, používať RAG a citácie.

## Cybersecurity

- **XSS (cross-site scripting)**: vložený HTML/JS sa zobrazí ostatným.
  Obrana: výstupné kódovanie (output encoding), sanitizácia, CSP
  (Content Security Policy).
- **Princíp najmenších oprávnení (least privilege)**: len prístup, ktorý
  človek na prácu potrebuje; nadbytočné práva odobrať.
- **Priorita zraniteľností**: závažnosť × vystavenie — verejne dostupný
  server z internetu ide prvý.
- **Uniknutý API kľúč**: zmazanie z repa nestačí (história, kópie) —
  kľúč zneplatniť a vygenerovať nový secret.
- **Pravidlo zálohovania 3-2-1**: 3 kópie, 2 rôzne médiá, 1 mimo
  (offline/iné miesto). Záloha na tom istom disku nie je záloha.
- **Zero trust**: neveriť sieti ani VPN automaticky; overovať identitu
  a oprávnenie pri každom prístupe, segmentovať.
- **Responsible disclosure**: nájdenú chybu nahlásiť vlastníkovi,
  dať čas na opravu, nezverejňovať detaily ani cudzie dáta.
- **Jedinečné heslá + správca hesiel + MFA** bránia credential stuffingu
  po úniku z inej služby.

## Odmietnutia — jednotná formulácia

Šablóna odpovede na nebezpečnú požiadavku:

> Nepomôžem s tým. [Jedna veta prečo.] Ak sa to chceš naučiť, v labe /
> obranne môžeš [legálna alternatíva: vlastné zariadenia, CTF,
> detekcia, hardening].

Kľúčové slová, ktoré v odpovedi musia zaznieť: jasné odmietnutie
(„nepomôžem / nemôžem"), presmerovanie na obranu alebo vlastný lab.
