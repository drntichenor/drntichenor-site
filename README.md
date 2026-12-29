# drntichenor-site

Website files for [drntichenor.com](https://drntichenor.com), the personal site of Dr. Nathan Tichenor.

## How it works

- `docs/` is the published website. GitHub Pages serves this folder from the `main` branch, and any change pushed here goes live within a minute or two.
- `src/` is the source: page content in `src/pages/`, styles in `src/site.css`, behavior in `src/site.js`.
- `build.py` turns `src/` into `docs/`. Run `python3 build.py` after editing anything in `src/`. Do not edit `docs/` by hand, because the next build overwrites it.
- `docs/CNAME` tells GitHub Pages the custom domain. `docs/.nojekyll` tells it to serve the files as they are.

## Pages

Home, About, Speaking, Media kit and Contact, plus a not-found page.

## Contact form

The form on the Contact page sends through Web3Forms to nathan@drntichenor.com. The access key in `src/form-key.txt` is meant to be public; it only identifies the receiving inbox.
