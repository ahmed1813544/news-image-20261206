# Sunday 6 December 2026 — the world's news in one picture

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/ahmed1813544/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/ahmed1813544/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

Entry for the [make.fun bounty news-image-20261206](https://make.fun/bounty/news-image-20261206):
sum up 6 December's world news in one image.

## The image

A newspaper-style front page, drawn in code, naming the day up front —
**SUNDAY, 6 DECEMBER 2026** — and covering the day's verified stories,
biggest first:

- **Tankers burn in the Strait of Hormuz** — Iran's Guards say five oil
  tankers exploded and caught fire during ship-to-ship transfers; the
  claim is unverified, and UKMTO reported separate tanker strikes near
  Fujairah
- **Fort Hood gunman executed by firing squad** — the first US military
  execution in 65 years
- **Reko Diq mine attack in Pakistan** — militants storm Barrick's
  copper-gold mine; 8 killed, dozens taken hostage
- **Russia's overnight barrage on Ukraine** — 123 drones and 25 cruise
  missiles; at least 12 killed; a drone hit a Christmas-tree crowd in
  Zaporizhzhia
- **China's satellite space-weapons test** (Reuters) — a satellite fired
  a projectile at a ground-launched missile
- **Markets: Bitcoin below $42,000**, Nasdaq −2.4%, Nvidia −7.8% to
  $138.81 after delaying its SEC filing
- Also: F-16 down over Hormuz, Houthis threaten Riyadh, Gaza storm,
  China tunnel fire, Manchester United 3–1 Coventry, Gambia votes,
  France halving Russian visas, TSMC's fifth Arizona fab.

## How it works

- `main.py` — the entrypoint the grader runs (Python 3.13, standard
  library only). It draws `entry.png` (1024×1024, 22,008 bytes) from
  scratch with a hand-written bitmap font and writes it to
  `/output/entry.png`. Two runs produce byte-identical output
  (sha256 `3a7b14fdd5a203ac009f1a8b6a804d7adceca679d05247156058f7b73f7e31a6`).
  No network at run time.
- `entry.png` — a copy of the verified build, for inspection.
