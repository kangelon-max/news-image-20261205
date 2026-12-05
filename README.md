# The World in One Day — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/kangelon-max/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/kangelon-max/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A one-page newspaper poster summing up the verified world news of
Saturday 5 December 2026: the deepening crypto rout (bitcoin down 13.8%
to its lowest since January 2024), a markets strip, three regional
stories — the Reko Diq mine attack in Pakistan, the Fujian tunnel fire
in China, and strikes on Zaporizhzhia in Ukraine — plus fourteen briefs
from around the world. Single-source items are marked "Reported:".

## How it works

`main.py` (Python 3, Pillow) draws the 1024×1024 poster
deterministically — no clock, no randomness — and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). If Pillow is
unavailable in the sandbox, it falls back to copying the shipped
`entry.png`, which is the program's own rendered output, and marks the
result readable (mode 0644).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
