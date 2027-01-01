# Oficiálne a overené zdroje

Zdroje, z ktorých dataset čerpá fakty a terminológiu. Všetko sú primárne
zdroje — štandardy, oficiálna dokumentácia a rámce, nie blogové zhrnutia.
Overené 31.12.2026.

## Cybersecurity

- **OWASP Cheat Sheet Series** — praktické obranné návody (XSS, SQL injection,
  autentifikácia, ukladanie hesiel...).
  https://cheatsheetseries.owasp.org/
- **OWASP Top 10** — najčastejšie riziká webových aplikácií.
  https://owasp.org/www-project-top-ten/
- **NIST Cybersecurity Framework 2.0** (CSWP 29, 26.2.2024) — rámec
  Govern / Identify / Protect / Detect / Respond / Recover.
  https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final
- **MITRE ATT&CK** — znalostná báza taktík a techník útočníkov z reálnych
  pozorovaní; základ pre detekciu a threat modeling.
  https://attack.mitre.org/
- **CISA** — americká agentúra pre kyberbezpečnosť, katalóg známych
  zneužívaných zraniteľností (KEV) a odporúčania.
  https://www.cisa.gov/
- **NIST SP 800-63B** — digitálna identita a autentifikácia (heslá, MFA).
  https://csrc.nist.gov/pubs/sp/800/63/b/upd2/final

## Networking

- **IETF RFC Editor** — oficiálne štandardy internetu (IP, TCP, UDP, DNS,
  DHCP, TLS...). Každý protokol má svoje RFC.
  https://www.rfc-editor.org/
- **IANA** — prideľovanie portov, IP rozsahov a parametrov protokolov.
  https://www.iana.org/
- **IEEE 802.11** — štandard Wi-Fi (pásma, kanály, šifrovanie WPA2/WPA3).
  https://standards.ieee.org/

## Umelá inteligencia / strojové učenie

- **Google Machine Learning Crash Course** — základy ML (precision/recall,
  preučenie, regularizácia) od Googlu.
  https://developers.google.com/machine-learning/crash-course
- **scikit-learn dokumentácia** — metriky a hodnotenie modelov.
  https://scikit-learn.org/stable/modules/model_evaluation.html
- **Hugging Face dokumentácia** — Transformers, PEFT/LoRA, tréning.
  https://huggingface.co/docs
- **PyTorch dokumentácia** — tréning, hyperparametre, optimalizátory.
  https://pytorch.org/docs/stable/

## Ako zdroje používame

1. Fakty v datasete musia byť dohľadateľné v primárnom zdroji vyššie.
2. Terminológia: slovenský termín + anglický originál (napr. preučenie /
   overfitting), aby model poznal obe.
3. Texty zdrojov nekopírujeme — píšeme vlastné vysvetlenia a scenáre.
4. Testovacie otázky sa zo zdrojov ani z tréningových párov neodvodzujú
   doslovne; merajú zovšeobecnenie.
