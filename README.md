# Kapicade

A one-page showcase for our browser games, with a promo card for each.

| Game | Play | Source |
|---|---|---|
| **Sortie!**: 3D space combat | https://sortiethegame.com (mirror: https://lordnukem.github.io/sortie/) | [lordnukem/sortie](https://github.com/lordnukem/sortie) |
| **Skyrise**: a tower-building sim for phones | https://lordnukem.github.io/skyrise/ | [lordnukem/skyrise](https://github.com/lordnukem/skyrise) |
| **MMORPG NPC Simulator**: be the shopkeeper and quest giver | https://lordnukem.github.io/mmorpg-npc-simulator/ | [lordnukem/mmorpg-npc-simulator](https://github.com/lordnukem/mmorpg-npc-simulator) |

Plain HTML and CSS: `index.html`, `styles.css` and `assets/promo/`. No build step, no scripts.

## Publish

Settings → Pages → Deploy from a branch → `main`, folder `/ (root)`. The page then appears at
https://lordnukem.github.io/Kapicade/.

## Promo art

Every picture in `assets/promo/` is a real screenshot of the game, framed, cropped and titled by
`tools/promo.py`. Nothing is painted or AI-generated. The screenshots come from `tools/capture.mjs`,
which drives each game in a headless browser (Playwright and Chromium).

To rebuild:

```sh
# serve each game locally
(cd ../skyrise && python3 -m http.server 8772) &
(cd ../mmorpg-npc-simulator && python3 -m http.server 8766) &
(cd ../sortie && python3 -m http.server 8771) &

node tools/skyrise-tower.mjs ../skyrise > /tmp/tower.json     # a busy Skyrise tower to photograph

# THREE_DIR: an unpacked `npm pack three@0.160.0`. Only needed when Sortie's CDN is unreachable.
TOWER_JSON=/tmp/tower.json THREE_DIR=/tmp/three/package node tools/capture.mjs /tmp/shots

python3 tools/promo.py /tmp/shots       # needs Pillow and the Inter font
```

Notes on the captures:
- The tower script lifts Skyrise's unlocks inside its own process only. The game is unchanged.
- The capture switches off Sortie's pause-on-blur in its own browser only, because headless
  browsers have no focus or pointer lock.

## Adding a game

1. Copy one `<article class="game">` in `index.html`.
2. Set its `--accent` colour, text and links.
3. Add a capture to `tools/capture.mjs` and a card to `tools/promo.py`.
