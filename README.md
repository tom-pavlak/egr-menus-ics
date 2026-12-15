# EGR Menu Calendars

An unofficial community project for East Grand Rapids families. The
[district menu page](https://www.egrps.org/district-information/departments/operations/food-service/menus)
links all three elementary schools to a shared breakfast menu. The site offers
that calendar, three elementary lunches and breakfast and lunch at both
secondary schools.

## Preview and launch

1. Push to `main`. The **Refresh menu calendars** workflow tests the build,
   installs a pinned [school-menu](https://github.com/tom-pavlak/school-menu)
   revision and generates eight calendars. Download the successful run's
   `github-pages` artifact, unzip it and extract `artifact.tar` to inspect the site.
   Publishing and scheduled builds are off by default.
2. When ready, select **Settings → Pages → GitHub Actions** as the publishing source.
   Under **Settings → Secrets and variables → Actions → Variables**, add the
   repository variable `PUBLISH_PAGES` with value `true`.
3. Run **Actions → Refresh menu calendars → Run workflow** on `main`. Check
   the deployment URL and try a calendar subscription over HTTPS.

Once enabled, pushes to main and the daily 12:30 a.m. America/Detroit schedule
refresh the site. GitHub may delay scheduled runs. If a feed fails, deployment
is skipped and the last successful site stays online. Disabling the variable
stops further deployments but leaves the existing site online.

## Local development

Use Python 3.11+ and Rust 1.88+ with the sibling checkout, or install
the pinned CLI from the workflow and omit the PATH override.

```sh
python3 -B -m unittest discover -s scripts
cargo build --locked --release --manifest-path ../school-menus/Cargo.toml
PATH="$PWD/../school-menus/target/release:$PATH" python3 scripts/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Tests run offline. The real build needs Health-e Pro access. Edit the feed
list in `scripts/build.py` and the matching links in `docs/index.html`.
Keep published filenames stable for subscribers. The build ignores existing
`docs/feeds` snapshots and publishes only the generated `_site` directory.

Each menu has a copy button. Without JavaScript the page shows selectable
subscription URLs. These default to https://tom-pavlak.github.io/egr-menus-ics
so set `SITE_URL` at build time if publishing under another address.

## License

[MIT License](LICENSE)
