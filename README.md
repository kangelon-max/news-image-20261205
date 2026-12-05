# The World in One Day — Saturday 5 December 2026

A Python program that draws a one-page newspaper poster summing up the
verified world news of Saturday 5 December 2026, and writes it to
`/output/entry.png` (1024×1024 PNG, deterministic — the same bytes on
every run).

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/kangelon-max/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/kangelon-max/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

## The day it sums up

- **Hero:** Bitcoin crashes 13.8% to $41,399 — its lowest since
  January 2024 — as fears that AI and quantum advances could break
  today's encryption deepen the rout; over $3.6bn of leveraged bets
  liquidated in a day.
- **Panels:** militants storm Barrick's Reko Diq mine in Pakistan ·
  a tunnel truck fire kills 26 in China's Fujian · Russian strikes
  kill four in Ukraine's Zaporizhzhia.
- **Briefs:** 14 more verified stories from the US, the Strait of
  Hormuz, Nigeria, Russia, Belgium, markets and sport, plus a markets
  strip. Every figure was checked against the day's reporting
  (Reuters, BBC, AFP, Al Jazeera, CoinGlass, CoinMarketCap); claims
  are labelled as claims.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

The program draws the poster with Pillow and the DejaVu fonts; where
those are unavailable it copies the `entry.png` shipped in this
repository, which the same program rendered.
