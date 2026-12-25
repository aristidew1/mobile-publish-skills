---
name: ship-mobile-app
description: Entry point to publish or test a mobile app on Apple and Google stores. Use when asked to ship, publish, release or put an app on TestFlight, the App Store, Google Play or an internal test track, for iOS, Android or both. Orders the steps and picks the right asc-*, gplay-* and app-store-review skill for each.
---

# Ship a mobile app

Work on one app at a time. Reach internal testing on each store before any public release.
Load the skill named at each step: it holds the exact commands, this file only orders them.

## 1. Before anything

- Read the project's own release docs and CI files first; they win over the generic advice here.
- Find the bundle ID, the Android package name, the version and the build number. Check them against the store before raising them.
- Check the tools: `asc --help`, `asc auth status`, `gplay --help`, `gplay auth status`. If one is missing or signed out, say so.
- No Mac: iOS must be built on a remote Mac. Prefer Xcode Cloud when the project is set up for it (`asc xcode-cloud`, see `asc-cli-usage`).

## 2. Apple

| Step | Skill |
| --- | --- |
| Bundle ID, capabilities, certificates, profiles | `asc-signing-setup` |
| Create the app record (no public API, needs a visible browser) | `asc-app-create-ui` |
| Archive and upload with Xcode | `asc-xcode-build` |
| Follow a build | `asc-build-lifecycle` |
| TestFlight groups and testers | `asc-testflight-orchestration` |
| Check the code against the guidelines | `app-store-review` |
| Texts, languages, screenshots | `asc-metadata-sync`, `asc-localize-metadata`, `asc-shots-pipeline` |
| Ready to submit? | `asc-submission-health` |
| Submit and release | `asc-release-flow` |

## 3. Google Play

| Step | Skill |
| --- | --- |
| Signed bundle (AAB) | `gplay-gradle-build` |
| Scan the bundle | `gplay-preflight` |
| Testers | `gplay-testers-orchestration` |
| Internal test, then promotion | `gplay-release-flow` |
| Texts and screenshots | `gplay-metadata-sync`, `gplay-screenshot-automation` |
| Ready to submit? | `gplay-submission-checks` |
| Staged rollout | `gplay-rollout-management` |

The app must already exist in Play Console. A recent personal developer account may also have to run a closed test before production: check what the console asks for.

## 4. Rules

- Run the dry run first when the command has one, and show the plan.
- Get the user's explicit yes, per app and per store, before submitting for review, releasing to the public, changing a price, or deleting or revoking anything. A `--confirm` flag is not that yes.
- Privacy, data safety, age rating, export and trader declarations bind the user legally: draft the answers from the code, and let the user approve them.
- Sign-ins, passwords, verification codes, contracts, tax and bank details are for the user.
- Never print keys or commit them. Keep `.p8`, `.p12`, keystores and service account JSON files outside the repository.
- Turn off the `asc` telemetry with `ASC_TELEMETRY_DISABLED=1`.
- Do not use `asc-wall-submit` unless the user asks for it: it lists the app on a public page.
- Report what the store shows, not what the command was expected to do.
