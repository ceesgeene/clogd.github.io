# clogd.github.io

The CLOGD website at <https://clogd.github.io>: a landing page and every released version of
the [specification](https://github.com/clogd/clogd-spec), each at `spec/<major>.<minor>/`.

## How it is built

`build.py` reads a clone of `clogd/clogd-spec` and builds each minor version from its highest
`vX.Y.Z` tag: the chapters as HTML, `grammar.ebnf`, and the conformance files at their
repository paths: `conformance/vectors.schema.json` and `conformance/vectors/`. A schema is
also written to the address its `$id` gives, so 0.1's `spec/0.1/schema.json` keeps working. `spec/` redirects to the newest version. The landing
page is `site/index.md`; `site/style.css` styles every page.

```bash
git clone https://github.com/clogd/clogd-spec ../clogd-spec
uv run build.py --spec ../clogd-spec   # writes _site/
python3 -m http.server -d _site
```

The Pages workflow builds the site on every push and deploys it from `main` of
`clogd/clogd.github.io`. After a spec release, run it by hand (Actions → Pages → Run
workflow); a weekly run picks up a release that was missed.

## License

MIT; see [LICENSE](LICENSE).
