# நாள் நலம் - KL Panchangam app

Installable web app (PWA) of the daily Thirukanitha Panchangam for Kuala Lumpur, in Tamil and English.

## Files
- `index.html`: the app (date picker, Tamil/English toggle, four views, share image, copy summary)
- `tpl_en.html`, `tpl_ta.html`: the panchangam designs (same light-mode design as the Facebook posts)
- `data.json`: precomputed panchangam, 1 Nov 2026 to 31 Dec 2027
- `manifest.webmanifest`, `sw.js`, `icon-192.png`, `icon-512.png`: what makes it installable and work offline

## Put it online free (GitHub Pages)
1. Create a free account at github.com and a new public repository, e.g. `kl-panchangam`.
2. Click "Add file" > "Upload files" and drop in every file in this folder. Commit.
3. Settings > Pages > Source: "Deploy from a branch", branch `main`, folder `/ (root)`. Save.
4. After about a minute the app is live at `https://<your-username>.github.io/kl-panchangam/`.
5. On a phone, open that link in Chrome (Android) and choose "Install app", or in Safari (iPhone) choose Share > "Add to Home Screen".

## Add another year
Run `python3 precompute.py 2026-11-01 2028-12-31 data.json` (needs `pip install pyswisseph`),
upload the new `data.json`, and change `CACHE = "klp-v1"` to `"klp-v2"` in `sw.js` so phones pick up the new data.
