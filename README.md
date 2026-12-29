![guidebook: plain-language guides, refreshed when your project changes](assets/readme-banner.png)

# guidebook

Plain-language guides, refreshed when your project changes.

Made by [Byterive](https://byterive.com).

NetSuite and integration studio. We connect business systems and share our tools.

Version 0.3.3 · early, working

## What it does

We built guidebook to turn a project into guides that people who are not the author can read. It reads the project folder, writes guides for different readers (a client, a new teammate, a maintainer), builds them as web pages, and refreshes only the pages whose sources changed when you run `update`. It writes through `.guidebook/`, `docs/guide-src/` and the output folder (`docs/guide/` by default) and is not meant to edit your own files. It stops with a message if one of these folders is, or holds, a link that leaves the project. A link there that points to another place inside the project is followed, and what it points to can be overwritten.

![How Guidebook works: read the project files, init to approve guide versions, build pages for each reader version, update when the project changes, serve a local preview](assets/workflow.png)

## Install

As a Claude Code plugin, through the Byterive marketplace:

```
/plugin marketplace add Byterive/kit
/plugin install guidebook@byterive-kit
```

The tool also runs from a clone of this repository (see below).

## Try it

1. `/guidebook:guide init`
   It proposes guide versions with reasons. Add `--yes` to approve; it then writes `.guidebook/guide.json` and builds the first guide.
2. `/guidebook:guide status`
   It says whether the guide is fresh or stale, and why.
3. `/guidebook:guide update --no-model`
   It rewrites only the pages whose sources changed and keeps your edits to page text. With `--no-model`, nothing is sent to Claude.

![Sample project: the home page of a guide built by guidebook init without --model, with the banner that says the guide shows the project as of its last build](assets/guide-page.png)

*Sample project, built without the model.*

## Commands

There are two ways to run guidebook:

- In Claude Code: `/guidebook:guide init`, `status`, `update` or `serve`, on the project you have open.
- From a clone of this repository: `python scripts/guidebook <command> <project folder>`. Without a folder it uses the current one. Use this for `pages`, `build` and `facts`, which `/guidebook:guide` does not list.

The tool itself never stops to ask a question. `docs/guide/` below is the default output folder; the `output` setting can name another folder inside the project.

### init: set up a guide

- Use it: the first time, when the project has no guide.
- Flags: `--yes` approves the proposal. `--versions a,b` picks versions (`layman`, `client-or-investor`, `teammate`, `maintainer`, `quick-start` or your own name). `--dry-run` lists the files a first run would create (not the model's cache files; if `.kickoff/guide.json` lists versions, leave `--versions` off). The list can differ if `.kickoff/guide.json` describes versions as objects or `docs/guide-src/` already holds pages, and web pages are not built if the output folder already holds files of the same name that do not look like guidebook's. `--model` lets Claude write the "In plain words" sections. `--max-calls N` limits model calls (default 20).
- Writes: nothing without `--yes`. With it: `.guidebook/`, `docs/guide-src/` and `docs/guide/`. If `.guidebook/guide.json` already exists, it changes nothing. If `.kickoff/guide.json` lists versions, those are built, even when you pass `--versions`.
- Asks: in Claude Code, Claude is told to ask which versions you want and whether the model may write, before anything is written.
- Model: only with `--model`.
- Example: `python scripts/guidebook init . --versions layman,maintainer --yes`

### status: is the guide up to date?

- Use it: after the project changed, or before you share the guide.
- Flags: none.
- Writes: nothing. No model call.
- Result: exit code 0 when all is fresh. Exit code 1 when a page is stale or missing, the web pages are not built or out of date, or a page holds text that looks sensitive.
- Example: `/guidebook:guide status`

### update: refresh what changed

- Use it: when `status` says the guide is stale.
- Flags: `--version NAME` (one version), `--no-model`, `--max-calls N` (default 20), `--dry-run` (a plan: no model call, nothing written), `--preview` (like `--dry-run`, but the model may be called and its answers are saved in `.guidebook/cache`).
- Writes: the changed pages, `<page>.proposed.md` for a page you edited, the web pages, and its records in `.guidebook/`. It does not ask first. In Claude Code, Claude is told to show a `--dry-run` list first when more than a few pages would change.
- Model: yes, unless you pass `--no-model`. A page rewritten with `--no-model` has no "In plain words" section, even if it had one.
- Example: `/guidebook:guide update --no-model`

### serve: read the guide in a browser

- Use it: to look at a built guide and refresh it with a button.
- Flags: `--port N` (default 8765), `--model`.
- Writes: nothing when it starts. The "Check and update" button runs `update` and writes what `update` writes, without asking again.
- Model: only with `--model`, up to 20 calls per press. Without it, a page the button rewrites has no "In plain words" section.
- Example: `/guidebook:guide serve` (the address is http://127.0.0.1:8765; only your own computer can reach it)

### pages: write the Markdown pages

- Use it: to rewrite all pages, for example after you update guidebook itself.
- Flags: `--version NAME`, `--no-model`, `--max-calls N` (default 20), `--dry-run`, `--preview` (both as for `update`).
- Writes: `docs/guide-src/`, `<page>.proposed.md` for pages you edited, and its records in `.guidebook/`. It does not build the web pages.
- Model: yes, unless you pass `--no-model`. With `--no-model` the pages it rewrites lose their "In plain words" sections.
- Example: `python scripts/guidebook pages . --dry-run`

### build: make the web pages

- Use it: after `pages`, or after you edit a page by hand.
- Flags: none.
- Writes: `docs/guide/` and its records in `.guidebook/`. No model call. Exit code 1 if there are no pages to build. Nothing is built, and the exit code is 2, if the output folder holds a file of the same name that does not look like one of guidebook's, or if a page or folder name holds `"`, `<`, `>` or `:`.
- Example: `python scripts/guidebook build .`

### facts: collect the facts only

- Use it: to see how many files and facts guidebook finds in a project.
- Flags: `--dry-run` reports without writing.
- Writes: `.guidebook/facts.json`. No model call.
- Example: `python scripts/guidebook facts . --dry-run`

`python scripts/guidebook --version` prints the version. A setting of `"enabled": false` in `.kickoff/guide.json` stops `init`, `status` and `update`; `pages`, `build`, `facts` and the `serve` button do not check it.

Pages land in `<project>/docs/guide-src/<version>/` and the web version in `<project>/docs/guide/`. If you edit the text of a generated page (below the `---` header) and its sources change too, the new text goes to `<page>.proposed.md` and your page is left alone. If you change only header lines such as the title or summary, the next rewrite of that page replaces them. Kickoff integration: `docs/kickoff-contract.md`.

**The skill:** Claude may start the `guidebook` skill by itself when you ask for a guide, manual or plain-language explanation of a project, after a thread wrap-up, or when a guide may be out of date.

## Needs and limits

- Python 3.10 or newer, and the `markdown` package (`pip install markdown`).
- Claude Code is optional. Without it, guidebook writes the pages without model text (`--no-model`). With it, `init --model`, `serve --model` and the model steps of `pages` and `update` send text taken from your project (after the scrubbing described below) to Claude through `claude -p`, and the answers are cached on disk in `<project>/.guidebook/cache`. To send nothing, add `--no-model` to `pages` and `update`, and leave `--model` off `init` and `serve`.
- It writes only `.guidebook/` and `docs/guide-src/` (plus the built guide, in `docs/guide/` by default); links inside them are followed (see "What it does"). It skips git-ignored files (outside a git repository, or when git cannot list the files, it reads `.gitignore` itself and misses some patterns, such as `notes/private/`). It also skips files named `.env`, `*.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `id_ed25519*`, `id_ecdsa*`, `id_dsa*`, `secret.*`, `client_secret*`, `service-account*`, `service_account*`, `token.json`, `passwords.*`, `secrets.*`, `credentials.*`, names that start with `secrets-`, `secrets_`, `credentials-` or `credentials_`, names where `-`, `_` or `.` comes right before `secrets.` or `credentials.` (such as `db_credentials.json`), and names that start with `.env.`, `.env-` or `.env_`. Except for `.md` files, it also skips names with `secrets` or `credentials` between two of the signs `-`, `_` and `.` (such as `db_credentials_old.json`), and these names for passwords, API keys, private keys and tokens: `password.*`, `password-*`, `*-password.*`, `passwords-*`, `*-passwords.*`, `*api-key.*`, `*api-keys.*`, `apikey.*`, `*-apikey.*`, `apikeys.*`, `*-apikeys.*`, `*private-key.*`, `*private-keys.*`, `privatekey.*`, `*-privatekey.*`, `token.*`, `*-token.*`, `*auth-tokens.*`, `*access-tokens.*`, `*refresh-tokens.*`, `*api-tokens.*`. In these names `-` can also be `_`, and right after a `*` at the start it can also be a dot. This includes code files such as `reset_password.py`; `tokens.json` and a page such as `managing-credentials-safely.md` are still read. It skips folders named `secrets`, `secrets.*`, `.secrets`, `credentials`, `.aws`, `.ssh`, `.gnupg`, `.env`, or starting with `.env.`, `.env-` or `.env_`. It scrubs the emails, tokens and absolute paths it recognises in file contents and model answers; file names, folder names, your guide settings and your own edits to pages are not scrubbed. Check the output before you share a guide.
- Updating from 0.2.x: the explanations are written again once, as their pages are rewritten, because cached answers from the older version are not reused (up to 20 model calls per run by default).
- A guide built with an earlier version from files that held a private key may hold that key, and `update` alone does not remove all of it. Copy any text you wrote in `docs/guide-src/` somewhere else (without the key). Then delete `docs/guide-src/`, `.guidebook/cache` and the built guide (`docs/guide/` by default; in another output folder delete only guidebook's files), keep the rest of `.guidebook/`, and run `update`.
- Still early. Where the project does not say something, the guide says "not known".
- Privacy: see [PRIVACY.md](PRIVACY.md).

## Support

Ask a question or report a problem on the [issues page](https://github.com/Byterive/guidebook/issues). Don't put private data in a public issue.

## Licence

License: MIT. Copyright (c) 2026 Junaid Iqbal (Byterive).

NetSuite is a trademark of its owner; this project is not affiliated with it.

*Independent project by Byterive. Not affiliated with or endorsed by Anthropic.* · [byterive.com](https://byterive.com)
