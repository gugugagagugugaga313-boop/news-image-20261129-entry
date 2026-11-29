# News Image — 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/gugugagagugugaga313-boop/news-image-20261129-entry/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/gugugagagugugaga313-boop/news-image-20261129-entry/reward.svg)](https://make.fun/c/news-image-20261129)

Entry for [news-image-20261129](https://make.fun/c/news-image-20261129)
on [make.fun](https://make.fun): sum up Sunday 29 November 2026's world
news in one image.

## The image

A one-day newspaper front page, drawn programmatically by `main.py`
(pure Python stdlib — a framebuffer, a hand-made 5x7 bitmap font, and a
hand-rolled PNG encoder). No network, no time, no randomness: two runs
write identical bytes.

- **Masthead:** THE WORLD IN ONE DAY — SUNDAY 29 NOVEMBER 2026
- **Lead:** Spain votes today in a snap general election — 38.7m voters,
  350 seats; polls put the PP ahead of Sanchez's PSOE, with far-right
  Vox possibly holding the key to power.
- **Taiwan:** KMT wins 11 of 22 local posts; the nuclear-restart vote
  passes with 62% backing.
- **Ukraine:** Russian drones kill 10 overnight, seven in Nizhyn;
  Kyiv hits Russian oil plants deep in Russia.
- **Gulf:** tankers hit by mines off Hormuz; the US defends the strait;
  Houthis claim strikes on Riyadh.
- **Sport:** Davis Cup final today — Spain v Italy in Bologna, 15:00 CET,
  a rematch of the 2025 final, Alcaraz leading Spain.
- **Also:** LA quake 5.0, UK pensions cyberattack, Myanmar strikes kill
  about 60, Netanyahu's unity offer to Eisenkot.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024 PNG, under 1 MiB).

## License

MIT. See [LICENSE](LICENSE).
