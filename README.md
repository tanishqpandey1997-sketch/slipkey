# Slipkey

**Give AI the slip.** Four small tools against AI scams, in one app that works offline.

![Slipkey](docs/cover.webp)

[Try it](https://slipkey.vercel.app) · [Case study](https://www.tanisqpandey.studio/case-study/slipkey/) · [Launch film](https://www.tanisqpandey.studio/case-study/slipkey/#film)

## What it does
- **Moving keys:** a keypad that moves its numbers at every unlock, so a video of your hand gives nothing away.
- **Code check:** shows how easy a PIN or Wi-Fi password is to guess.
- **Safe word:** a family word that tells a real call from a cloned voice, with a practice call.
- **Script check:** reads a command someone told you to paste and explains the risky parts.

Everything runs on your device. The app makes no network calls and saves only which tools you've finished.

## Run it
```bash
python3 -m http.server 5600 --bind 127.0.0.1
```
Open http://127.0.0.1:5600 for the site and http://127.0.0.1:5600/app/ for the app. There is nothing to install.

## Test it
```bash
node test/checks.test.mjs
```

## What's inside
| Folder | What it holds |
|---|---|
| `app/` | The app, in plain HTML, CSS and JavaScript |
| `app/slip-pad.js` | The moving keypad as a reusable `<slip-pad>` element |
| `mac/` | Swift wrapper for the Mac app |
| `blender/` | Python scripts that model and render the 3D phone and props |
| `video/` | The launch film's edit, voice and sound |

## Good to know
Slipkey is a concept for awareness and defence. Script check matches known patterns, so a clean result doesn't prove that a command is safe. The Mac app isn't signed with an Apple developer account, and none of this has had a security audit.
