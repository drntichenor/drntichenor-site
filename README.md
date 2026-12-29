# drntichenor-site

Website files for [drntichenor.com](https://drntichenor.com), the personal site of Dr. Nathan Tichenor.

## How it works

- `docs/` is the published website. GitHub Pages serves this folder from the `main` branch, and any change pushed here goes live within a minute or two.
- `src/` is the source: page content in `src/pages/`, styles in `src/site.css`, behavior in `src/site.js`.
- `build.py` turns `src/` into `docs/`. Run `python3 build.py` after editing anything in `src/`. Do not edit `docs/` by hand, because the next build overwrites it.
- `docs/CNAME` tells GitHub Pages the custom domain. `docs/.nojekyll` tells it to serve the files as they are.

- `src/partials/` holds blocks shared by more than one page, such as the contact lanes on Home and Contact.

## Pages

Home, About, Speaking, Media kit and Contact, plus a not-found page.

## Contact details

The contact lanes list the Texas A&M address (ntichenor@tamu.edu), the BCDC address (ntichenor@tamus.edu), the office phone, the speaking and media address, Impact Leadership Co. and social links. `docs/nathan-tichenor.vcf` is a contact card visitors can save to their phone; it is generated in `build.py`.

## Contact form

The form on the Contact page sends through Web3Forms to nathan@drntichenor.com. The access key in `src/form-key.txt` is meant to be public; it only identifies the receiving inbox.
