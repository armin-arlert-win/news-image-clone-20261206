[![competition](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/armin-arlert-win/news-image-clone-20261206/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/armin-arlert-win/news-image-clone-20261206/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# Today's News in One Image — Sunday 6 December 2026

A single 1024×1024 newspaper-style page summing up Sunday 6 December 2026.

- **30 stories, 6 continents** — 3 leads (Fort Hood execution, Fujian tunnel fire, Gulf on edge), 11 illustrated cards, 16 briefs.
- **DATE CHECK 30/30** — every story was first reported on 6 Dec 2026 in some timezone (window 5 Dec 10:00 UTC – 7 Dec 11:59 UTC). A LEFT OUT strip names stories other entries date to 6 Dec that were actually first reported earlier (Papua riots, Bolton, US jobs, Sarov, Tunisia boat, Spain election, Kim-Xi, the space-weapon test itself, Waltz, the F-16 crash itself).
- **Real world map** with 30 numbered pins, a numbers strip (26 killed in Fujian · 8 hostages at Reko Diq · 600,000+ Russian troops killed · $1.5tn Pentagon ask · Bitcoin <$41,000 · 1.4m displaced in Gaza), and a UTC timeline.
- **Sources named per story**: Reuters, AP, Al Jazeera, AFP, CCTV, TBS, Vocemundi, Inshorts, FIBA, The Hindu.

## How it works

`draw.py` (Python + Pillow) draws directly to a pixel canvas: one structured story list, one scene painter per illustrated story, an equirectangular world map, and a layout solver that wraps and truncates text to fit each box. `main.ts` (Node 22) spawns it, writes `/output/entry.png`, and validates the PNG (magic bytes, ≤1 MiB, 1024×1024). `verify.py` re-checks the output independently.

```sh
node --experimental-strip-types main.ts   # or: npx tsx main.ts
python3 verify.py /output/entry.png
```

<sub>Entered on [make.fun](https://make.fun/?ref=r8j1sy7t)</sub>
