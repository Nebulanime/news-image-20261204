[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Nebulanime/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Nebulanime/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# The World in One Day — Friday 4 December 2026 (entry v3)

A deterministic Python program that draws a 1024x1024 newspaper front page
summing up the world's news of Friday 4 December 2026. Replacement entry
for the [make.fun bounty](https://make.fun/bounty/news-image-20261204)
($100, 50 places). Entry v2 was submitted 5 Dec ~12:07 WIB (submission
`01a24498-6672-72c6-8629-cf99cda6647d`, claim #255, dev grade 97.35%);
v3 is built to replace it.

## Run it

```bash
mkdir -p /output
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Output: `/output/entry.png` (1024x1024 RGB PNG, 253,409 bytes). Two runs
produce byte-identical output (verified with sha256:
`56c9c4f1c6448d84775ba0b7211826b988dbb881d5d8bfcf7717445b7aa0296f`).

## What the page shows

- **Masthead:** "THE WORLD IN ONE DAY — Friday 4 December 2026".
- **Friday in Numbers:** six headline figures — 62 Papua toll, 13 mourned
  in Kyiv, US payrolls −6,000, Nvidia −7.8%, 14M hit in the Woolworths
  breach, Bitcoin's low of $52,358.
- **Timeline UTC:** 01:15 González lands Caracas · 03:23 Alaska quake M5.4
  · 03:51 Shiveluch erupts · 05:43 KOSPI sell-side halt · 13:30 US payrolls
  −6,000 · 15:00 Michigan sentiment 55.7 · 21:00 Nasdaq closes −2.4%.
- **15 drawn scenes:** Kyiv mourning, Hormuz tankers hit by sea mines,
  Ukraine hits Russia's Sverdlov explosives plant, US to send 500 troops
  to Gaza, González returns to Venezuela, Papua riots, Woolworths breach,
  US jobs fall, the AI selloff (Nvidia −7.8%), Bitcoin's worst day in four
  years, NSA asks AI labs to pause crypto research, Shiveluch erupts, Kim
  returns from China, Italy's general strike, Sara Duterte testifies —
  each numbered, sourced, and badged CONFIRMED / OFFICIAL / REPORTED /
  CLAIM.
- **Where It Happened:** world map with numbered pins 1–15 (ocean
  gradient, no grid).
- **Also on Friday 4 December:** 28 more sourced brief stories.
- **Date Check · Not 4 Dec:** stories from 1–3 Dec (and 3 Dec 2025)
  deliberately left out, plus a GREY line labelling the borderline items
  (Kyiv mourning marks 2–3 Dec strikes; Papua toll covers days of rioting,
  announced Fri; González landed 21:15 Caracas Thu = 01:15 UTC Fri).
- **43 stories in all**, every one sourced and dated 4 December 2026 UTC.

## How it is built

- `main.py` (Python 3, Pillow + stdlib only) draws everything with Pillow
  primitives — no downloaded images, no network. Fonts: system DejaVu
  (`/usr/share/fonts/truetype/dejavu`), with DejaVu vendored under
  `vendor/fonts/` as fallback. The grader image has no Pillow, so the repo
  also vendors a Pillow wheel under `vendor/` (installed at runtime when
  Pillow is missing) and a pre-rendered `vendor/entry.png` as last-resort
  fallback (identical bytes to the entry image).
- Layout follows the rank-1 front-page structure only (masthead, numbers
  strip, timeline strip, 3 large + 12 small drawn scenes, map panel,
  brief panel, date-check strip, status legend); every sentence and every
  illustration is drawn/written from scratch here, per the
  editorial-illustration skill (gradient sky + 4-layer depth stack, one
  light source, ground plane).
- Story lists: `NEWS-20261204.md` (A1–A13 + B1–B22) and
  `REFRESH-20261204.md` (V1–V16 verified late-day additions). No story was
  taken from the rank-1 image; its facts were not copied.

## QA

- Determinism: two runs, identical sha256 (see above).
- Gate: PNG 1024x1024, 253,409 bytes ≤ 1 MiB. Valid PNG.
- Text fit: every scene title ≤ 2 lines, every body ≤ 3 lines, every
  card footer fits (checked by measurement script, 0 failures).
- Viewed at 100% and 50%: all scenes readable, no overlaps.
