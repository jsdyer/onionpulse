# Onion Pulse

A browser-only timeline of the Tor network using daily, aggregate estimates published by The Tor Project. Compare countries and territories for estimated relay or bridge users. Explore worldwide relay and bridge counts, relay bandwidth, estimated unique v3 onion addresses, and estimated v3 onion-service traffic. Set a date window, inspect it with a pointer or the keyboard, and download the visible series as CSV. The research cards open example date ranges from the Tor Metrics timeline.

<!-- coolcode:guide -->
Compare public and onion server download times over Tor, then switch to timeouts for the same dates. Rank countries by changes in typical daily client estimates and open a month to inspect the largest daily rise or fall. The Canadian example explains the October 2026 counting anomaly.
<!-- /coolcode:guide -->

## The late-October 2026 spike

The [Canadian relay-user CSV](https://metrics.torproject.org/userstats-relay-country.csv?start=2026-05-21&end=2026-11-16&country=ca) reproduces all 180 daily values in the May 21–November 16 view. October 27 had 72,078 estimated clients, October 28 had 753,803, October 29 peaked at 2,070,762, and November 6 had 71,704. The estimate at the peak was 27.3 times the median of the preceding four weeks ending October 27 (75,914). These are UTC days and geographic attribution comes from Tor’s GeoIP lookup.

The [Tor relay discussion](https://forum.torproject.org/t/tor-relays-re-does-the-begin-dir-attack-affect-user-count-metrics/22366) and [operator’s follow-up](https://forum.torproject.org/t/snowflake-daily-operations-october-2026-update/22421) connect the network-wide spike with repeated directory requests from older clients after a protocol change. Tor released 0.4.9.16 on November 4 to mitigate the problem. The source provides no count of distinct people or their activities. The chart preserves Tor’s estimates, flags the affected window and shows the observed peak and median for each selected series.

## Data and interpretation

[The Tor Project](https://metrics.torproject.org/) releases its [CSV data](https://metrics.torproject.org/stats.html) under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Onion Pulse generates its own charts from those files. The build queries eight documented CSV endpoints from January 2021 onward. It validates column headers and numeric measurements, preserves missing days, and prepares a worldwide snapshot and individually downloadable country/territory files. The interface displays both the date the snapshot was built and the most recent observed date. Coverage differs by series and geography. New measurements can arrive after the observation date.

Tor estimates clients from aggregate directory requests. Directory counts, measurement coverage, and client behaviour can affect the series. The app displays no user or service identities. [Tor Metrics News](https://metrics.torproject.org/news.html) provides context about events near observed changes. Inspect the [measurement methodology](https://metrics.torproject.org/reproducible-metrics.html) and linked charts when drawing conclusions.

## Performance and country comparisons

[Download performance](https://coolcode.ca/onionpulse/?metric=medium) uses the Tor Project’s [download times](https://metrics.torproject.org/stats.html#torperf) and [timeout and failure fractions](https://metrics.torproject.org/stats.html#torperf-failures). Both destinations use Tor. For each UTC date, measure and transfer size where applicable, the importer keeps only measurement services reporting both public and onion values. It takes the median across those services separately for each destination. Download times are medians of service medians and include partial transfers of larger files. Rates are medians of service percentages. The inspector and CSV report the changing matched service count. No pooled request rate or individual connection speed can be inferred.

[Country comparisons](https://coolcode.ca/onionpulse/countries/) use the median of daily estimates in completed calendar months with at least 80% coverage. A reported zero counts. Missing observations stay missing. The year-over-year lists compare the same month, order by the absolute number gained or lost, and exclude unavailable pairs. The late-2026 anomaly is flagged when either compared relay month overlaps it. Click either month for daily values. The timeline’s largest changes compare consecutive UTC days only and choose the first tied date.

## Run locally

Run `python3 scripts/build.py` with Python 3.11 or later, then `python3 -m http.server 8000 --directory dist`. Open http://localhost:8000/. Add `--input-dir /path/to/csvs` to build from saved CSVs with the six names recorded in `FILES` plus `torperf.csv` and `torperf-failures.csv`. Run `python3 -m unittest discover -s tests` and, with Playwright and Chrome installed, `python3 scripts/check_browser.py`. Set CHROMIUM_EXECUTABLE_PATH to use another Chromium binary. The existing daily build regenerates the monthly index, performance series and sitemap. Push to main to publish.

The GitHub Pages workflow builds the static directory. A failed download or invalid upstream CSV stops that build. Once deployed, all charts work with the same-origin snapshot and the browser’s built-in APIs. Asset paths are relative and work under the CoolCode project subdirectory.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/onionpulse/actions) with the [published freshness data](https://coolcode.ca/onionpulse/data/snapshot.json).
<!-- /schedule-reliability -->
