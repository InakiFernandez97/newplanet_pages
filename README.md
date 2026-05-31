# Project layout and partials

This repository contains a static site. I added a small utility to
extract and unify the header and footer into `partials/` and to
generate a `dist/` output for testing.

Files added:

- `partials/header.html` — extracted header (banner) from `index.html`
- `partials/footer.html` — extracted footer from `index.html`
- `scripts/unify_layout.py` — script to create a backup, extract partials and generate `dist/` (for testing)
- `.gitignore` — ignores `dist/` and possible `backup_*` folders

Recommended workflow:

1. Create a branch for changes (e.g. `restructure/layout`).
2. Run `python scripts/unify_layout.py` to generate `dist/` locally for review.
3. Make adjustments to `partials/*` as needed.
4. Commit changes and open PR from your branch.
