# Homelab a VLAN — poznatky

Vlastné zhrnutia pre dataset: ako sa stavia domáci lab, segmentácia siete
a kde čo v homelabe nájdeš. Zdroje: SOURCES.md.

## VLAN základy

- **VLAN (Virtual LAN)** rozdelí jeden fyzický switch na viacero oddelených
  sietí. Zariadenia v rôznych VLAN sa navzájom nevidia, kým to router/
  firewall výslovne nepovolí. Štandard IEEE 802.1Q — rámec nesie značku
  (tag) s číslom VLAN.
- **Access port** patrí do jednej VLAN, pripája sa naň koncové zariadenie
  (PC, kamera, tlačiareň), ktoré o VLAN nič nevie.
- **Trunk port** prenáša viacero VLAN naraz medzi switchmi alebo switchom
  a routerom; rámce sú označené tagmi.
- **Inter-VLAN routing** robí router alebo L3 switch — bez neho VLAN-y
  medzi sebou nekomunikujú. Firewall pravidlá rozhodujú, ktorá VLAN smie
  kam (napr. PC → server áno, IoT → PC nie).
- **Každá VLAN má vlastnú podsiet a DHCP rozsah** (napr. 192.168.10.0/24
  pre PC, 192.168.20.0/24 pre IoT, 192.168.30.0/24 pre lab).
- **Managed switch** je podmienka — neriadený (unmanaged) switch VLAN
  nevie. Pri kúpe hľadať „802.1Q VLAN" v špecifikácii.
- **mDNS/Bonjour** (objavovanie tlačiarní, Chromecast) neprechádza medzi
  VLAN automaticky — treba mDNS reflector/repeater na routri.

## Typické rozdelenie domácej siete

| VLAN | Čo tam patrí | Pravidlo |
|---|---|---|
| Rodinná / PC | počítače, mobily rodiny | smie na internet aj k serveru |
| IoT | kamery, žiarovky, TV, vysávač | len internet, nič dovnútra |
| Hosťovská | návštevy | len internet, izolácia klientov |
| Lab / servery | homelab server, NAS, kontajnery | prístup len z PC VLAN |
| Management | správa switcha, routra, AP | len z jedného admin zariadenia |

Dôvod: kompromitovaná kamera alebo žiarovka sa nedostane k NAS ani PC,
aj keď má slabé heslo a starý firmvér.

## Kde čo v homelabe nájdeš

- **Router / firewall** — hranica siete: NAT, DHCP, DNS, firewall pravidlá,
  inter-VLAN routing, VPN server. Všetko medzi VLAN a internetom ide cez neho.
- **Managed switch** — rozvádza káble, drží VLAN-y na portoch, často aj
  PoE (napájanie kamier a AP po kábli).
- **Access point (AP)** — Wi-Fi; lepšie AP vie vysielať viac SSID, každé
  namapované na inú VLAN (domáca / IoT / hosťovská).
- **Server** (mini PC, starý desktop) — beží na ňom hypervízor (napr.
  Proxmox) alebo Docker; služby v kontajneroch/VM: NAS, médiá, zálohy,
  monitoring, vlastné appky.
- **NAS / úložisko** — súbory a zálohy; zálohy podľa pravidla 3-2-1,
  aspoň jedna kópia offline alebo mimo domu.
- **UPS** — záložné napájanie pre server, switch a router; pri výpadku
  dá čas na čisté vypnutie, chráni disky a dáta.
- **Monitoring** — sledovanie, čo beží (uptime, teploty, disky, sieť);
  upozornenie, keď niečo spadne.
- **Vzdialený prístup** — VPN domov (WireGuard, Tailscale) namiesto
  otvorených portov; nič z labu nevystavovať priamo na internet.
- **Lokálne DNS** (napr. Pi-hole) — blokovanie reklám a preklad
  lokálnych názvov (server.lan) pre celú sieť.

## Praktické zásady

1. Najprv nakresli mapu siete: zariadenia, VLAN-y, podsiete, pravidlá.
2. Management rozhrania nikdy na internet; správa len z management VLAN.
3. Predvolené heslá všade zmeniť, firmvér aktualizovať.
4. Služby vystavovať von len cez VPN alebo reverse proxy s HTTPS
   a autentifikáciou.
5. Zálohovať konfigurácie (router, switch, Proxmox) — po poruche
   obnova za minúty namiesto hodín.
6. Jedna zmena naraz a otestovať; sieť sa ladí ťažko, keď sa zmení
   päť vecí súčasne.
