# MoonDeck with Vibepollo

This guide installs the complete streaming path:

```text
Steam game page -> MoonDeck -> Moonlight on Steam Deck
                                  |
                                  v
Vibepollo on Windows -> MoonDeckStream -> MoonDeckBuddy -> Steam game
```

Vibepollo is the Windows streaming host. The official Moonlight Flatpak remains the client on Steam Deck. MoonDeckBuddy handles Steam launching and monitoring; it is paired separately from Moonlight.

## 1. Install Vibepollo and MoonDeckBuddy on Windows

1. Install or update [Vibepollo](https://github.com/Nonary/Vibepollo) and complete its initial web setup.
2. Install the `.exe` from the [MoonDeckBuddy fork releases](https://github.com/andymuniz/moondeck-buddy/releases).
3. Start MoonDeckBuddy and leave its tray application running. Enable its Windows-startup option if desired.
4. Allow MoonDeckBuddy through Windows Firewall on private networks.
5. Check the Buddy log. With current Vibepollo installations it should report a selected file similar to `C:\Program Files\Apollo\config\apps.json`.

If automatic discovery fails, open Buddy settings and set `sunshine_apps_filepath` to the full path of the host's `config\apps.json`. An explicitly configured path intentionally overrides every registry-discovered installation.

## 2. Add MoonDeckStream to Vibepollo

Open Vibepollo's web interface, go to **Applications**, and add an application with these values:

| Field | Value |
| --- | --- |
| Name | `MoonDeckStream` |
| Command | `"<MoonDeckBuddy install directory>\bin\MoonDeckStream.exe"` |
| Working directory | Leave blank/default |
| Detached commands | Leave empty |
| Continue streaming if the application exits quickly | Off |

Leave other process-wait settings at their defaults. Save the application and verify its name is spelled exactly `MoonDeckStream`.

Buddy only reads the host application file; it does not edit it. Future Buddy upgrades therefore cannot overwrite other Vibepollo applications.

## 3. Install and pair Moonlight on Steam Deck

1. Switch the Steam Deck to Desktop Mode.
2. Open Discover and install **Moonlight** (`com.moonlight_stream.Moonlight`).
3. Open Moonlight, add the Windows PC if it is not discovered, and complete the PIN pairing with Vibepollo.
4. In Vibepollo's client management, ensure the Steam Deck client may list and launch applications, stream, send input, and control the session.
5. Confirm `MoonDeckStream` is visible in Moonlight. You do not need to launch it manually.

Vibepollo may add invisible ordering characters to application names. This MoonDeck fork reads the raw advertised list and supplies the matching decorated name to Moonlight automatically. It works with legacy ordering either enabled or disabled.

## 4. Install MoonDeck on Steam Deck

1. Install [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) in Desktop Mode if it is not already installed.
2. Download `moondeck.zip` from the [MoonDeck fork releases](https://github.com/andymuniz/moondeck/releases).
3. Open Decky's developer settings and use its plugin-from-ZIP installation option.
4. Return to Gaming Mode and open MoonDeck from Decky's plugin menu.

## 5. Connect MoonDeck to Buddy

1. Open MoonDeck's **Host Selection** page.
2. Scan for the Windows PC or add its IP address manually.
3. Select the host and start Buddy pairing.
4. Enter or approve the displayed PIN in MoonDeckBuddy on Windows.
5. Confirm Buddy status changes to **Online**.
6. Leave the host application setting as `MoonDeckStream`.

Moonlight pairing and Buddy pairing are independent; both must succeed.

## 6. Verify a complete launch

1. Open a native Steam game's normal library page on Steam Deck.
2. Use the MoonDeck launch button.
3. Confirm Vibepollo begins a session, Buddy reports streaming, and the requested Steam AppID launches.
4. Confirm video, audio, and controller input.
5. End the Moonlight session and verify Buddy clears its streaming state.
6. Repeat with an imported or non-Steam game if those are part of your library.

## Troubleshooting

- Open `https://<windows-host>:59999/apiVersion` to check basic Buddy reachability. A certificate warning is expected for Buddy's local certificate.
- Check Windows Firewall if MoonDeck finds Vibepollo but cannot reach Buddy.
- Verify Vibepollo's entry is named exactly `MoonDeckStream` and points to the installed `MoonDeckStream.exe`.
- Check `/tmp/moondeck-runner.log` and `/tmp/moondeck-runner-moonlight.log` on Steam Deck.
- Check the MoonDeckBuddy log beside its settings on Windows for the selected `apps.json` path and launch errors.
- If an older, unmodified MoonDeck build cannot find the application, temporarily disable Vibepollo's legacy application ordering. This fork should not require that workaround.
- If listing works but launch or input is rejected, review the paired Steam Deck client's permissions in Vibepollo.
- Buddy listens on TCP port `59999`; allow it only on trusted/private networks.

## Creating your own releases

### MoonDeck

Open the fork's **Actions -> Build -> Run workflow** page. The tag must equal `v` followed by the version in `package.json`, initially `v1.11.3-vibepollo.1`. The workflow runs TypeScript and Python tests, builds `moondeck.zip` and the optional CLI binaries, and publishes a prerelease.

### MoonDeckBuddy

Open **Actions -> Build and publish -> Run workflow**. The tag must match the numeric project version plus `MOONDECK_BUDDY_VERSION_SUFFIX`, initially `v1.10.0-vibepollo.1`. The workflow tests Windows and Linux builds and publishes the Windows installer, portable archive, and Linux AppImage as a prerelease.

Both workflows reject mismatched or existing tags. Normal pushes and pull requests build and test without publishing.
