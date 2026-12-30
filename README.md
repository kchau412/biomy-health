# Biomy website

The pages are built from `site-src/`. Do not edit the built HTML by hand.

- `python3 site-src/build.py` builds the real site into this folder.
- `python3 site-src/build.py --test DIR` builds a private test copy.
- `site-src/kit.json` holds recipes, swaps and flavours. `site-src/tpl` holds the approved page designs.
- `assets/consent.js` is the only place that loads Google, and only after a yes.
- The site before December 2026 is on the branch `website-v1-archive`.
