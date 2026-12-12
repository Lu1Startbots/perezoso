# Perezoso 🦥 — Claude reads for you

[![MIT License](https://img.shields.io/badge/license-MIT-0a5c56)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/Lu1Startbots/perezoso?color=ffcd3c)](https://github.com/Lu1Startbots/perezoso/releases/latest) [![Validar](https://github.com/Lu1Startbots/perezoso/actions/workflows/validar.yml/badge.svg)](https://github.com/Lu1Startbots/perezoso/actions/workflows/validar.yml)

> **Too lazy to read?** Plug this in and Claude reads your requirements documents (or your whole project) and explains them to you. You don't read a single line.

*Perezoso* is Spanish for "sloth". A free, open-source (MIT) gift from **Starbots** to the community. It runs on **the Claude subscription you already have**: no API keys, no new accounts.

🌐 Project page (Spanish and English): https://lu1startbots.github.io/perezoso/ · 🇪🇸 [Leer en español](README.md)

[![The Perezoso page: Too lazy to read?](docs/img/pagina-en.png)](https://lu1startbots.github.io/perezoso/?lang=en)

## What it does

1. **Finds the document by itself.** No file paths: copy the file (Ctrl+C), say roughly what it's called or what it's about, and Perezoso finds it. If there's a v1, v2 and final, it picks the newest.
2. **Reads all of it.** PDF, Word, Excel, PowerPoint, LibreOffice, Markdown, HTML, RTF, TXT, CSV — with tables, numbering, review comments, footnotes and tracked changes.
3. **Explains it in one minute**, citing the page for everything, and flags vague phrases ("etc.", "TBD", "may", "and/or", "will be notified"…).

Commands (their names are in Spanish), or just ask in plain words:

| Command | What you get |
|---|---|
| `/perezoso:leer` | 1-minute summary + full report: numbered requirements with their source page, scope, dates, money, gaps, contradictions and a clarity traffic light |
| `/perezoso:proyecto` | Your whole project or folder explained: what it is, how it's built, what's missing |
| `/perezoso:resumen` | Just the essentials |
| `/perezoso:preguntas` | Questions for the client, ready for email or WhatsApp |
| `/perezoso:historias` | User stories with Gherkin acceptance criteria |
| `/perezoso:riesgos` | Red flags and what to negotiate before signing |
| `/perezoso:estimar` | Ballpark hours and timeline (and cost with your rate) |
| `/perezoso:comparar` | What changed between versions, including quiet changes |
| `/perezoso:backlog` | CSV for Jira, Linear, Azure DevOps, Trello… or a GitHub Issues script |
| `/perezoso:escuchar` | Reads it to you out loud (a ~3-minute audio script) |
| `/perezoso:voz` | Pick the voice: your computer's, Edge neural voices, local Piper, your own server (VoiceStudio, Kokoro-FastAPI, LocalAI…) or any voice CLI |
| `/perezoso:explicar` | Explained simply: like to a kid, for your boss or for the tech team |
| `/perezoso:checklist` | What to deliver in a tender, or whether your proposal complies |
| `/perezoso:copiado` | Reads whatever you copied (a file or text) |
| `/perezoso:ayuda` | The menu |

## Install

**Claude Code** (terminal or the desktop app's Code tab):
```
/plugin marketplace add Lu1Startbots/perezoso
/plugin install perezoso@perezoso
```
or from your system terminal:
```bash
claude plugin marketplace add Lu1Startbots/perezoso
claude plugin install perezoso@perezoso
```

**Cowork and the app chat:** Customize → Plugins → Add → Add marketplace → `Lu1Startbots/perezoso` → pick **perezoso** from the list and add it.

**claude.ai in the browser (skill only):** download `perezoso-skill.zip` from the [latest release](https://github.com/Lu1Startbots/perezoso/releases/latest) → Customize → Skills → + → Create skill → Upload a skill → in Settings → Capabilities turn on "Code execution and file creation" (or "Create and edit files") → attach your document and ask.

**Requirements:** Python 3.8+ (standard library only). Linux already has it; on a Mac, type `python3` in Terminal and accept the developer tools install (or `brew install python`); on Windows, `winget install Python.Python.3.12`. Optional: `pip install pypdf` for better PDFs, LibreOffice for old .doc/.xls/.ppt files.

Try it with the bundled sample: `/perezoso:leer soda`.

## Privacy

- The scripts run on your computer with standard Python and never connect to the internet.
- The text Claude reads goes to Claude like any conversation, under your account's terms.
- Perezoso never sends emails, creates tickets or uploads files on its own: it drafts them and asks you.
- Text pulled out of your documents is kept in `~/.perezoso/textos/` and deleted automatically after 7 days.
- System and Piper voices are 100% local; Edge sends the audio script to Microsoft; a server voice goes to the server you configure. Server keys live in an environment variable, never in files.

## Updating

`claude plugin marketplace update perezoso`, then `claude plugin update perezoso@perezoso` (or use the `/plugin` menu), and open a new Claude Code session (or run `/reload-plugins`).

While a Perezoso command runs, Claude can use only the plugin's own things without asking: its instructions, its 4 reading scripts (find, extract, review, compare) and its `~/.perezoso/textos/` folder. Making audio, installing a voice or opening a scanned PDF outside your folder still asks for permission.

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). To try your changes locally: `claude --plugin-dir .`

`main` is protected: changes come in through pull requests, must pass the automatic **Validar** check and are approved by a maintainer. Please read the [code of conduct](CODE_OF_CONDUCT.md). Found a security issue? Don't open an issue: see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
