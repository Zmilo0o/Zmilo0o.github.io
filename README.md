# zmilooo.store

Simple, server-less, minimalistic website client built using `Vue.js`.

The site is only a skeleton. The items it shows are in `static/products.json`,
which is generated from the
[Vinted profile](https://www.vinted.sk/member/102890073). Don't edit it by hand.

## Updating the items

```sh
make sync
```

This opens the profile's item data in your browser. Copy the whole page
(⌘A ⌘C), press Enter in the terminal, then commit and push. It needs macOS and a
browser that is signed in to Vinted.

Vinted has no public API for regular accounts and blocks scripts (HTTP 403),
which is why the data goes through your browser and not through CI.

## Other commands

```sh
make serve   # preview at http://localhost:8000
make check   # validate static/products.json
```

The profile is set by `VINTED_USER` and `VINTED_HOST` at the top of the `Makefile`.

Every push to `main` runs `make check` and deploys the site to GitHub Pages.
