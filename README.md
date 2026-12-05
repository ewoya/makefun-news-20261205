# makefun-news-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ewoya/makefun-news-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ewoya/makefun-news-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Saturday 5 December 2026 on one page: a lead story with room to breathe, ten
cards for the rest of the day — each carrying its region, its field and the hour
it broke — and a nine-line strip of what else happened. Twenty stories across
eleven regions, from Kyiv to Cabo Verde.

The lead is Kyiv's third consecutive night under ballistic missiles: four
districts hit, one killed, twelve hurt, and Germany promising more air defence.
The ten cards run from the blast heard over Riyadh and the tanker strike off
Hormuz to the fire at a Russian nuclear centre, bitcoin breaking $50,000, US payrolls
falling 6,000, the OECD's 3.2% growth call for 2026, the strongest El Nino on
record, Sydney past 41.7C, landslides killing 40-odd across Uganda and Kenya this
week, and John Bolton jailed for six months.

The also-today strip carries Russia summoning the British and French envoys over
a fake call transcript, the UN's day against unilateral sanctions, Japan's
security-document rewrite, the Philippine vice-president denying impeachment,
Cambodia's $300m arms plan, Gonzalez home in Venezuela, Bolivian inflation near
20%, stolen Matisse works recovered in Brazil, and a bus crash in India.

Every mark is geometry: no photographs, no downloaded icons, no text lifted from another
entry. The footer names the wires the reporting came from — Reuters, AP, AFP,
BBC, Bloomberg, CCTV, Xinhua.

## The files

`main.py` is the runnable entry. It proves the PNG is whole — signature, IHDR
first, at least one IDAT, every chunk inside the file, the stream ending exactly
at IEND, 1024x1024, under 1 MiB — then writes exactly those bytes to
`/output/entry.png`.

`render_page.py` is the program that drew the page: Pillow only, system URW
Nimbus fonts, no network, no clock, no randomness. Two runs write identical
bytes. Every pictogram is painted on its own layer and clipped to its card, so
no shape can spill into a neighbour or into the gutter.

```sh
python3 render_page.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## The image

`entry.png`: 1024x1024, drawn at 2048 and sampled down for clean edges.

Licensed under the MIT licence in `LICENSE`, the same file the kit's starter ships.
