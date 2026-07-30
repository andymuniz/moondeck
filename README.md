# MoonDeck for Vibepollo

A Decky Loader plugin that launches Steam games through the official Moonlight client. This fork adds automatic support for Vibepollo's application-ordering names while remaining compatible with Apollo and Sunshine.

MoonDeck runs on Steam Deck and coordinates with [MoonDeckBuddy](https://github.com/andymuniz/moondeck-buddy) on the host PC. Vibepollo is the Windows streaming host; it does not replace the Moonlight client on Steam Deck.

See the [Vibepollo setup guide](docs/vibepollo-setup.md) for complete Windows and Steam Deck installation instructions.

## Install from a release

1. Install [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) on Steam Deck.
2. Download `moondeck.zip` from this fork's [Releases](https://github.com/andymuniz/moondeck/releases).
3. Use Decky's developer/plugin ZIP installation option to install the archive.

The initial fork version is `1.11.3-vibepollo.1`.

## Build locally

On Linux or macOS with Node.js, pnpm, Git, and the Decky CLI prerequisites:

```sh
pnpm run setup
pnpm run test
PYTHONPATH=defaults/python python -m unittest discover -s defaults/python/tests -v
pnpm run build:plugin
```

The installable archive is generated at `out/moondeck.zip`. Copy `.env.example` to `.env` and configure the Steam Deck connection values before using `pnpm run deploy` for developer deployment.

The `Build` GitHub Actions workflow performs the same checks and builds. Run it manually with the version tag matching `package.json` to create a versioned prerelease.

## Internal data

- Settings: `/home/$USER/.config/moondeck/settings.json`
- Backend log: `/tmp/moondeck.log`
- Runner log: `/tmp/moondeck-runner.log`
- Moonlight log: `/tmp/moondeck-runner-moonlight.log`

Frontend messages are written to the Steam web console.

## License

GNU GPLv3. This is a compatibility fork of [FrogTheFrog/moondeck](https://github.com/FrogTheFrog/moondeck).
