# Try the portfolio as a recruiter

The site is still plain HTML/CSS/JS: no web framework, npm install or build is needed to publish it. These dependencies are test tools only.

From this folder, use Node 24 and Python 3:

    npm ci --ignore-scripts
    npx --no-install playwright install chromium
    npm test

The suite starts the local project-Pages preview, exercises four routes under `/victorn198/`, and prevents third-party requests from reaching the network. It covers the proof/contact route, keyboard and locale navigation, absent JavaScript, and intentional/failed preview loading. The embedded test document is a controlled fixture: these checks do **not** certify that an external demo works. Set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to reuse a local compatible Chromium. To run against a different **local** preview use `PORTFOLIO_TEST_ORIGIN=http://127.0.0.1:PORT`.

To compare repeatable local loading work, start the project preview at the repository root (`python scripts/preview.py --root . --port 4173`) then run `npm run measure` here. It verifies the same reader path in one warm-up and seven cold contexts on a 390×844 viewport. Output distinguishes local bytes/DOMContentLoaded from the third-party hosts contacted before any explicit preview click. It is not a field performance score or a measurement of the remote dashboards.
