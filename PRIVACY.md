---
title: guidebook privacy policy
summary: What guidebook reads, writes and sends, how long data is kept, and how to contact us.
keywords: [guidebook, privacy, data, policy]
status: confirmed
updated: 2026-12-29
---

# guidebook privacy

This page says what guidebook does with your data. It applies to guidebook version 0.3.3 and later releases, until a newer version of this file replaces it. Date: 2026-12-29.

## What it reads
The files in the project folder you point it at. It skips git-ignored files (outside a git repository, or when git cannot list the files, it reads `.gitignore` itself and misses some patterns, such as `notes/private/`). It also skips files named `.env`, `*.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `id_ed25519*`, `id_ecdsa*`, `id_dsa*`, `secret.*`, `client_secret*`, `service-account*`, `service_account*`, `token.json`, `passwords.*`, `secrets.*`, `credentials.*`, names that start with `secrets-`, `secrets_`, `credentials-` or `credentials_`, names where `-`, `_` or `.` comes right before `secrets.` or `credentials.` (such as `db_credentials.json`), and names that start with `.env.`, `.env-` or `.env_`. Except for `.md` files, it also skips names with `secrets` or `credentials` between two of the signs `-`, `_` and `.` (such as `db_credentials_old.json`), and these names for passwords, API keys, private keys and tokens: `password.*`, `password-*`, `*-password.*`, `passwords-*`, `*-passwords.*`, `*api-key.*`, `*api-keys.*`, `apikey.*`, `*-apikey.*`, `apikeys.*`, `*-apikeys.*`, `*private-key.*`, `*private-keys.*`, `privatekey.*`, `*-privatekey.*`, `token.*`, `*-token.*`, `*auth-tokens.*`, `*access-tokens.*`, `*refresh-tokens.*`, `*api-tokens.*`. In these names `-` can also be `_`, and right after a `*` at the start it can also be a dot. This includes code files such as `reset_password.py`; `tokens.json` and a page such as `managing-credentials-safely.md` are still read. It skips folders named `secrets`, `secrets.*`, `.secrets`, `credentials`, `.aws`, `.ssh`, `.gnupg`, `.env`, or starting with `.env.`, `.env-` or `.env_`. It knows them by name, not by content. It scrubs the emails, tokens and absolute paths it recognises in file contents and model answers; file names, folder names, your guide settings and your own edits to pages are not scrubbed.

## What it writes and where
Only three places in your project: `.guidebook/` (including a cache of model answers in `.guidebook/cache`), `docs/guide-src/` and the built guide (`docs/guide/` unless you set another output folder inside the project). It is not meant to edit your own files. A link there that points to another place inside the project is followed, and what it points to can be overwritten.

## What it sends and to whom
With `--no-model`, nothing is sent anywhere.

With Claude Code present, the model steps of `pages` and `update` send text taken from your project, after the scrubbing above, to Claude through `claude -p`. That is your own Claude Code, so the text goes where Claude Code sends your prompts.

`guidebook serve` starts without the model, so its Check and update button sends nothing anywhere. If you start it with `--model`, the button, like `init --model`, sends project text, scrubbed as above, with the names of its source files and your reader and tone settings, to Claude through `claude -p` for changed pages that get an "In plain words" section, up to 20 calls per press, and nothing else leaves your computer.

The `serve` command shows the guide on `http://127.0.0.1:8765`, which only your own computer can reach. guidebook has no other connection to a website or service.

## How long data is kept
The guide, its sources and the cache stay in your project folder until you delete them. guidebook keeps nothing anywhere else.

## Who it is for
We do not design guidebook for people under 18, and we do not knowingly collect data from them.

## Other software
guidebook runs inside Claude Code. Claude Code and the other tools it works with handle your data under their own terms. This page covers only guidebook.

## Contact
Use the contact details on [byterive.com](https://byterive.com), or open an issue at [github.com/Byterive/guidebook/issues](https://github.com/Byterive/guidebook/issues) for questions and problem reports. Don't put private data in a public issue.

*Independent project by Byterive. Not affiliated with or endorsed by Anthropic.* · [byterive.com](https://byterive.com)
