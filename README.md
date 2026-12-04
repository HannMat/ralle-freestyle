# Ralle Freestyle — Website

Statische One-Page-Site, kein Build-Schritt. Der Film ist die Seite: Scrollposition → `video.currentTime`.

## Start
```bash
python3 serve.py            # http://127.0.0.1:8112/
```

## Abnahme
```bash
python3 check_assets.py     # stumm, 960x540, feste Keyframes, Groessenlimits
python3 check_site.py       # 1280 / 390 / reduce, Scrub vor+rück, keine Fremd-Hosts
```

## Assets neu bauen
```bash
./scripts/encode.sh <original.mp4> public/img/film-02.mp4 7.8
./scripts/stitch-reel.sh                 # hero.mp4 (2 Clips, xfade) + reel.mp4 (6 Clips)
```
Originale: `~/Documents/ralle-freestyle-assets/` (nicht im Repo).

## Stand der Filme
Die aktuell eingebauten Clips sind **Ken-Burns-Zooms aus Ralles Fotos** (Platzhalter, keine KI).
Sobald Google-Flow-Clips existieren: Originale nach `~/Documents/ralle-freestyle-assets/film-01…06-original.mp4`
legen, `scripts/stitch-reel.sh` laufen lassen, `check_assets.py` + `check_site.py` prüfen.

## Freigaben (Ralle, 04.12.2026)
- Beide Fotos zeigen Ralle, Location (Graffiti-Kopf) ist freigegeben.
- Foto-Upload zu Google Flow und Veröffentlichung von Gesicht, Name, Stadt, Instagram: erlaubt.
- Texte sind vorerst Demo-Texte, keine echten Zahlen.

## Fallen
- `http.server` kann kein Range → Chromium hängt in `seeking`; deshalb `serve.py`.
- Playwright erwartet Chromium-Build 1248, installiert ist 1228: `check_site.py` nimmt das vorhandene Binary.
