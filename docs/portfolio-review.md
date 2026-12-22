# Architecture decision: keep the recruiter path independent of the demos

A hiring reviewer needs to find Victor’s role, inspect the work behind a claim, and reach him. A working dashboard helps, but none of those three actions should depend on a third-party app, JavaScript or a portfolio framework.

| Decision | Evidence and trade-off |
|---|---|
| Keep four static pages, in two languages. | The existing Pages project already serves all four URLs. Before this change, the pages existed but the scroll animation could hide work and contact links without JavaScript. Content-first CSS makes the existing HTML usable; a client-side rewrite would add another dependency without fixing the source of a claim. |
| Keep public proof beside each featured decision. | A live demo, a source file, an application tour and a screenshot prove different things. The recruiter pages link to actual DAX and SQL. The [project evidence register](project-evidence.md) distinguishes measurements in public snapshots from client outcomes. |
| Choose the demo before loading it. | Previously the homepage requested a remote font, and scrolling could contact a hosted app. Choosing an item now changes local selection; a second, explicit action opens or embeds it. If embedding fails, the ordinary link remains usable. System fonts avoid an external retrieval; local illustrations are retained. |
| Test what changes, without adding a site build. | Local checks cover the Pages subpath, EN/PT metadata, the actual share-image dimensions and evidence units. Browser tests use real navigation and a deliberately unresponsive test embed. Runtime visitors do not download the test dependencies. |

This decision is scoped to four maintained pages. Reconsider a *build-time* shared template if the number of locales or case pages grows and the checks repeatedly find editing drift. Adding a front-end framework or backend would not by itself address that maintenance cost.

**Review method.** The ICM [route map](../CONTEXT.md) remains the project entry. The review used the [PStack playbooks at the reviewed revision](https://github.com/backnotprop/pstack/tree/8dc8b6a4d148e04599f0f09ea5043e7a8f87a343): compare the alternatives, interrogate public evidence, reproduce failures before fixing them, measure a repeatable reader journey, and shorten the two-language handoff. [Repeat the browser checks](../tests/browser/README.md). Local timings are not field performance; a successful check is not deployment or proof of another app’s uptime.
