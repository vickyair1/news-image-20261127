# The World in One Image — Friday 27 November 2026

[![Competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/vickyair1/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/vickyair1/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Entry for the [news-image-20261127 bounty](https://make.fun/bounty/news-image-20261127): sum up 27 November 2026's world news in one image.

## The day

The lead is Zelenskyy's warning of a new massive Russian strike on Ukraine's power grid, as EU leaders split over a €45bn loan for Kyiv. Also covered: Washington's proposed 35% tariffs on Vietnam, a record $357bn Black Friday Cyber Week, the Bangkok refinery blast, the halted Europa League tie in Batumi, the Steelers releasing Aaron Rodgers, Sinner out of the Australian Open, Gaza's fourth winter in tents, Guinea-Bissau's vote put off two years, Gukesh holding Sindarov in game 3, New Zealand's final election count, and the Huntingdon train-stabbings verdict — plus 28 briefs, a numbers strip, a region tally and a timeline of the day as it broke. Every story is dated: anything already carried in the 26 November paper is left out and named in the DATE CHECK box at the foot of the page.

## How it is built

One Python script, `draw_frontpage.py`, draws the whole 1024×1024 front page with Pillow — system DejaVu fonts only, no photos, no network, no randomness, no timestamps. All 40 stories are hard-coded in the script as data, with a kicker, headline, body, source tag and taxonomy chip per story. `main.ts` (Node 22) is the entrypoint: it validates the shipped `entry.png` (PNG signature, at most 1024×1024, at most 1 MiB) and copies it to `$MAKEFUN_OUTPUT_DIR/entry.png`, falling back to `./output/entry.png`.

## Reproduce

```sh
python3 draw_frontpage.py
MAKEFUN_OUTPUT_DIR=out node main.ts
```

Running the draw script twice produces byte-identical PNGs. The image is 1024×1024, PNG, under 1 MiB.

## Licence

MIT — see [LICENSE](LICENSE).
