# Verify the four public routes

This portfolio intentionally has **no compilation or runtime dependency**. The four HTML documents are the deployable pages; the root README is a separate GitHub profile surface. Publishing remains an explicit, separate operation.

From repository root, using Python 3.10+:

```sh
python scripts/check_site.py
python -m unittest discover -s tests -p "test_*.py"
python scripts/preview.py --port 4173
```

Open **http://127.0.0.1:4173/victorn198/**. The preview reproduces the GitHub Pages **project** mount, including the trailing slash. It serves only the four pages, their linked CSS/JS/media, the share image and the sitemap. It does not expose the checkout, README, editorial notes, tests or directory listings. Stop with Ctrl+C. This does not deploy anything.

**After changing shared CSS or JavaScript**, run `python scripts/check_site.py --stamp-assets` and commit the resulting page link changes. Versions are derived from each file's bytes. Running the command again without changing the assets produces no diff. This is an editing helper, not an extra build required for visitors.

**What the gate checks.** Each page has its own canonical URL; PT and EN alternates refer to the corresponding portfolio or recruiter route, not the other section. The default matches the Portuguese landing page of that pair. Open Graph and Twitter use the same real PNG, whose dimensions are checked from its header. The sitemap lists all four canonical URLs, without invented update dates. The HTML/link check resolves anchors and both responsive image variants at the real mount; tests make actual loopback HTTP requests. External demo uptime, crawler indexing, and social-network cache refresh are not established by these checks.

The [Google Search guidance for localized pages](https://developers.google.com/search/docs/specialty/international/localized-versions) calls for discoverable reciprocal language versions. [GitHub Pages distinguishes project sites from account-root sites](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages); locally serving this checkout at `/` alone does not test the deployed path.
