# stratosight-data

Static cache of satellite orbital elements for the StratoSight app. A scheduled
job fetches CelesTrak GP data every two hours and publishes it to GitHub Pages,
so phones read from here and never from CelesTrak directly, in line with
CelesTrak's usage policy. Free: Actions and Pages cost nothing on a public repo.

Setup, once: in the repo settings, under Pages, set the source to
"GitHub Actions". The "Refresh GP data" workflow then publishes on every run,
every two hours, and can be run by hand from the Actions tab.

The app reads `https://kingjeffers100.github.io/stratosight-data/gp/<group>.json`
and `index.json`.
