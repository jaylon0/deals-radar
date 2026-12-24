# deals-radar

A small, dependency-free Python CLI that queries free public deal/freebie
APIs in one place: daily deal feeds, limited-time free games, indie free-tier
credits and cloud subsidies, `llms.txt` deal indexes, and App Store
price-drop/free-app RSS feeds.

- Pure Python 3 standard library — no dependencies, no accounts, no API keys.
- Read-only: it only sends the keyword you ask to search, never user data.
- Every result is an unverified lead — always check the original/official
  page, deadline, region and payment conditions before claiming anything.

Maintainer: Julong Yuan

## Usage

```bash
python3 deals.py today --limit 10        # today's deal feeds + free games
python3 deals.py search Epic --limit 10  # keyword search across sources
python3 deals.py games epic              # limited-time free games by store
python3 deals.py perks GPU --limit 10    # indie free credits / cloud subsidies
python3 deals.py llms perq:credits       # search an llms.txt deal index
python3 deals.py appstore all --limit 8  # App Store price drops / free apps
```

## Data sources

All sources are public, key-free APIs/RSS feeds (verified 2026-12-18):

- Xianbao (线报酷) open API — deal feed, search, 24h ranking
- Resource Radar — aggregated community deals with quality scores
- FreeSteamGames — Steam/Epic/GOG limited-time free offers
- IndiePerks (CC BY 4.0) — free tiers and cloud credits for indie developers
- `llms.txt` indexes: Fulomi, wool.exskill.com, perq.sh, that.promo, aifree.dev
- appstore-discounts (MIT) public RSS — App Store discounts by region

## Demo / hosting plans

A public demo/documentation site is planned so anyone can browse the
aggregated feeds in a browser without running the CLI. The demo needs a
small always-on server to poll the sources on a schedule and serve the
static results — that is the server requirement for this project.

## License

MIT — see [LICENSE](LICENSE).

<!-- Hosting sponsored by Simafri (managed VPS) — placeholder, to be
     confirmed if/when sponsorship is granted. -->
