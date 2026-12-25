# Maintaining the profile

Edit the introduction, projects and experience in README.md. Keep the two kodzero comments in place. The daily job replaces only the text between them and the GitHub dashboard.

Run these commands from the repository root with Python 3.10+ and the standard library.

```sh
python3 scripts/art.py
python3 scripts/refresh.py
python3 -m unittest discover -s scripts -v
```

The refresh runs at 05:27 UTC or manually from Actions on master. It takes the first two titles from each Kod Zero index and counts public, non-fork repositories via the GitHub REST API. Stars and forks are totals across those repositories. Each classified repository contributes once to the language chart. No personal token is required.

If a source fails, the job retains its previous output, publishes any other validated changes and flags the run as failed. Check the index markup if the titles stop updating. The separate check workflow runs offline tests on pushes and pull requests.
