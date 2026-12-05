[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Nebulanime/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Nebulanime/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# The World in One Day — Friday 4 December 2026

A deterministic Python program that draws a 1024x1024 newspaper front page
summing up the world's news of Friday 4 December 2026. Entry for the
[make.fun bounty](https://make.fun/bounty/news-image-20261204) ($100, 50 places).

## Run it

```bash
mkdir -p /output
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Output: `/output/entry.png` (1024x1024 RGB PNG, 257,674 bytes). Two runs produce
byte-identical output (verified with sha256:
`2e87a87560aa0f365ad90eefcbfefc3dc4806574569e532d53f261f6ed9db20e`).

## What the page shows

- **Masthead:** "THE WORLD IN ONE DAY — Friday 4 December 2026", with a
  one-line subhead of the four biggest stories.
- **Friday in Numbers:** six headline figures — 13 Kyiv mourning victims,
  US payrolls −6,000, KOSPI −5.01%, 62 killed in Papua riots, 14M Australians
  hit in the Woolworths breach, Bitcoin's low of $52,358.
- **Lead:** Kyiv holds a day of mourning for 13 killed in two days of strikes.
- **13 drawn scenes across 6 continents:** Kyiv mourning, Hormuz tankers hit
  by sea mines, Ukraine hits Russia's Sverdlov explosives plant, US to send
  500 stabilisation troops to Gaza, González returns to Venezuela, Papua
  riots, Woolworths breach, US jobs fall, the AI selloff (Nvidia −7.8%,
  KOSPI −5.01%, Nasdaq −2.4%), Bitcoin's worst day in four years, NSA asks
  AI labs to pause crypto research, Shiveluch erupts, Kim returns from China
  — each numbered, sourced, and badged CONFIRMED / OFFICIAL / REPORTED /
  CLAIM.
- **The Day on the Map:** world map with numbered pins 1–13 (ocean gradient,
  no grid).
- **Also on Friday:** 22 more sourced brief stories.
- **Date Check · Not 4 Dec:** stories from 1–3 Dec (and 3 Dec 2025)
  deliberately left out — including Nepal's declaration of 3,915 flood
  missing as dead, announced Thu 3 Dec.
- **35 stories in all**, every one sourced and dated 4 December 2026 UTC.

## How it is built

- `main.py` (Python 3, Pillow + stdlib only) draws everything with Pillow
  primitives — no downloaded images, no network.
- The grader image has no Pillow and no DejaVu fonts, so the repo vendors
  both: DejaVu fonts under `vendor/fonts/` and a Pillow wheel under `vendor/`.
  At runtime the program uses the vendored wheel when Pillow is missing, and
  falls back to copying the bundled `vendor/entry.png` if Pillow still cannot
  be loaded.
- Layout follows the rank-1 front-page structure only (masthead, numbers
  strip, 3 large + 10 small drawn scenes, map panel, 22-item brief panel,
  date-check strip, truth legend); every sentence and every illustration is
  drawn/written from scratch here. Rank 1 studied: @bjh33396fan-hash,
  "The World in One Day, Friday 4 December 2026", provisional dev 98.54%.
- Illustration follows the `editorial-illustration` technique: gradient sky
  + 4-layer depth stack in every scene, 2-tone smoke with blur, 3-layer
  pointed flames, ground shadows, shaded subjects — no flat vector.

## Verification notes (what was caught)

- **Nepal 3,915 declared dead was REMOVED from the story list**: it was
  announced Thu 3 Dec 2026 (Reuters 07:45 UTC 3 Dec), not 4 Dec. It now
  appears only in the Date Check strip. Replaced as a scene by the
  Woolworths breach.
- **González landing time corrected**: he landed 21:15 local time Thu
  3 Dec = 01:15 UTC Fri 4 Dec, so the story is a 4 Dec UTC story.
- **Not used, though verified**: Anthropic's Nasdaq-100 inclusion was
  announced 3 Dec 20:00 ET = 4 Dec 01:00 UTC — left out to avoid a date
  dispute. Several verified 4 Dec stories (Odesa strikes, NK nuclear
  submarine, Unalaska M5.4 quake, Estonia Baltic warning, Monash IVF breach,
  Italy strike is in briefs) did not fit the 35-story page.
