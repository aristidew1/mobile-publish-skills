# mobile-publish-skills

One Claude Code plugin to publish iOS and Android apps. It brings together three open source skill packs and keeps them up to date.

| Pack | What it does |
| --- | --- |
| [rorkai/app-store-connect-cli-skills](https://github.com/rorkai/app-store-connect-cli-skills) | App Store Connect, TestFlight, signing, submission, with the `asc` CLI |
| [tamtom/gplay-cli-skills](https://github.com/tamtom/gplay-cli-skills) | Google Play builds, tracks, listings and rollouts, with the `gplay` CLI |
| [safaiyeh/app-store-review-skill](https://github.com/safaiyeh/app-store-review-skill) | Checks an app's code against Apple's review guidelines |

`skills/ship-mobile-app` is the only skill written here: it puts the steps in order and picks the right skill for each.

## Install

```sh
claude plugin marketplace add aristidew1/mobile-publish-skills
claude plugin install mobile-publish@mobile-publish-skills
```

The skills drive two command line tools, installed separately: [`asc`](https://github.com/rorkai/App-Store-Connect-CLI) and [`gplay`](https://github.com/tamtom/play-console-cli). They need an App Store Connect API key and a Google Play service account. Never put these keys in this repository.

## Updates

`.github/workflows/sync.yml` looks at the three projects every six hours and commits what changed. Each commit links to the upstream changes, and `sources.lock.json` holds the exact commits in use.

Skills are instructions an agent follows, so `scripts/sync.py` refuses an update that brings anything other than plain Markdown, hidden characters, or a licence that is no longer MIT. The run then fails and nothing changes. It does not judge what the text says: read the linked changes when in doubt.

To update an installed copy, then restart Claude Code:

```sh
claude plugin marketplace update mobile-publish-skills
claude plugin update mobile-publish@mobile-publish-skills
```

Do not edit the copied skills: the next sync overwrites them. Change `sources.json` to add or remove a project.

## Licences

The three packs are under the MIT licence; their notices are in `licenses/`. They are community projects, not affiliated with Apple or Google.
