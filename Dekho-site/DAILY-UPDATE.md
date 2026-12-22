# Daily data refresh (every 24 hours, 04:00 IST)
How it works: a GitHub Action runs scripts/update.py daily. It looks up every title on TMDB (poster, platforms in India, TMDB score) and OMDb (IMDb + Rotten Tomatoes), writes data/ratings.json, and commits it. Netlify auto-deploys on each commit, so the site updates itself.
Setup once:
1. Free keys: themoviedb.org (Settings > API) and omdbapi.com.
2. Create a private GitHub repo with this folder (the .github folder must be included). Repo Settings > Secrets > Actions: add TMDB_KEY and OMDB_KEY.
3. Netlify > Add site > Import from GitHub (auto-deploy on push).
4. Actions tab > Daily Dekho data refresh > Run workflow to test it now.
If a lookup fails, yesterday's value stays. The new-releases list itself is still hand-curated; the next step is to feed it from TMDB's India streaming data.
