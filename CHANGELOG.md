---
title: guidebook changelog
summary: What changed in each public version of guidebook.
keywords: [guidebook, changelog, versions]
status: confirmed
updated: 2026-12-29
---

# Changelog

## 0.3.3 (2026-12-29)

- More private key text is removed from guides: most keys split into three or more pieces of 12 characters or longer after a BEGIN line, three or more pieces of 24 characters or longer without one, and a single piece of 60 characters or longer.
- Some shapes can still get through, such as pieces shorter than 12 characters, pieces shorter than 24 characters without a BEGIN line, one or two pieces shorter than 60 characters, keys in base64url or hex form, and the last piece of a split key. Check a guide before you share it.
- More secret file names are skipped, such as `my_secrets_prod.json`, `api_keys.json` and `password.txt`. The README lists them all.

## 0.3.2 (2026-12-29)

- Much more private key text spread over table rows, entries and list items is removed from guides; some shapes can still get through.
- A status row without a name no longer stops the run.
- More secret file names are skipped.
- Model calls always run `claude -p`; the `GUIDEBOOK_CLAUDE` environment variable is gone.
- Listing icon, support link and documentation link declared in `plugin.json`. PRIVACY.md names the issues page as a contact.
- README: a "Made by Byterive" line and a Support section.
