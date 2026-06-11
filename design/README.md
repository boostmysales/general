# Boost My Sales – Closer-Recruiting Creative

Generates the ad in all Meta formats from one template:
- Feed 1:1  → 1080×1080
- Portrait 4:5 → 1080×1350
- Story/Reel 9:16 → 1080×1920

## Eigenes Foto einsetzen
Lege dein Foto unter `design/assets/` ab:
- `chair.jpg`  → ein Master-Foto, wird je Format automatisch beschnitten, ODER
- `chair_square.jpg`, `chair_portrait.jpg`, `chair_story.jpg` → pro Format eigenes Crop
- `logo.png` (optional) → ersetzt den Text-Schriftzug durch dein Logo

Dann: `python design/build.py`  → Ergebnisse in `design/out/`.

Schrift: Inter (eingebettet). Markenfarben: Gold / Weiß / Schwarz.
