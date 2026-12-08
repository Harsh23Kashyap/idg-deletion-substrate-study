# website

The study site: a class filter, the image list, a four-score deletion strip per image, a compare picker (another image or the cohort mean) and a JSON case-card export.

- `npm ci`, then `npm run build` (runs build/project_data.py, then vite; writes dist/)
- `npm run check`: build/check_projection.py compares the site data with results/run-2
- `npm run preview`: serves dist/ on 127.0.0.1
- `python3 tools/check_export.py <card.json>`: checks an exported case card against data.json
- SITE_BASE sets the base path (default ./)
