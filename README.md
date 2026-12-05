[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/allany1/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/allany1/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Day — Saturday 5 December 2026

A one-page front page summing up Saturday 5 December 2026 in a single
image, built for the make.fun bounty
[Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205).

## What the image shows

- **29 sourced stories** from 6 continents, all dated 5 December 2026 (UTC).
- **11 numbered story cards**: Trump says the US blockade has cut Iran's
  oil exports to "zero"; a second Iranian sea drone destroyed in the
  Strait of Hormuz; Abu Dhabi talks end without a breakthrough; Papua
  unrest kills at least 62; a tunnel fire in Fujian kills 26; five die
  at Russia's Sarov nuclear centre; Lagarde elected WEF chair; OECD
  sees 3.2% world growth; Ebola passes 12,500 cases; Waltz named White
  House press secretary; Kim returns home after his China trip.
- **The Day in UTC** timeline, **Saturday in Numbers** stat band, a
  **Where It Happened** world map with numbered pins, **Also on
  Saturday** briefs, and a **Date Check** footer listing the prior-day
  stories that were excluded for having the wrong date.

## How it is made

`render.py` draws the 1024×1024 image from `stories.json` with Pillow
(flat vector art, no photos). `main.py` (Python standard library only)
copies the repository's single PNG to `/output/entry.png` and verifies
two runs hash to the same SHA-256.

```sh
python3 render.py   # writes entry.png (1024×1024, under 1 MiB)
python3 main.py     # copies entry.png to /output/entry.png
```

## Sources

Headlines were checked against reporting published on 5 December 2026
(UTC) from Xinhua, AP, AFP, IANS, Reuters, the OECD, the WEF, Africa
CDC and US CENTCOM, among others. Each card carries its source and a
status chip: CONFIRMED (verified), OFFICIAL (source statement) or TODAY
(reported today).

---

Made for the make.fun news-image bounty — join with my referral link:
https://make.fun/r/33e6nwxp
