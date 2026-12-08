# Contributing

- All commits must be GPG-signed and show Verified on GitHub.
- Work on a branch or fork and open a PR. One scan or one focused fix per PR. Never push to `main` and never merge your own PR.
- Transcribe what the handwriting says. Mark any uncertain reading with `[?]`. Do not normalise spellings, do not merge variants.
- Keep inference out of the data files. Notes about who someone might be do not belong here.
- Only add records from public archive indexes, with the direct scan URL in the file header.
- No living people, no personal data about anyone alive, no phone numbers, emails, ID numbers or tokens. `python tools/pii_scan.py` must pass.
- File layout: `tarnow/<zespol>/indexes/<book>/scan-NNN.md`, and `tarnow/<zespol>/acts/` for transcribed acts.
- After adding or changing a scan file, run `python tools/pii_scan.py` and `python tools/build_index.py` and commit the regenerated `surnames/` pages and `index.md` in the same signed commit. CI fails if they drift.
