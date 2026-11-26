# Share on Streamlit Community Cloud (free)

Your app is ready: `covid.py`, `requirements.txt`, `assets/`, `src/data.csv`, `.streamlit/config.toml`.

## 1. Put this folder on GitHub (public)

**Option A — website (no CLI)**

1. Go to [github.com/new](https://github.com/new)
2. Name: e.g. `covid-ward-dashboard`
3. **Public** repository, no README (you already have files)
4. On the repo page: **Add file → Upload files**
5. Upload everything in this folder **except** `app.py`, `streamlit-demo-app/`, `DEPLOY-AWS.md` (optional)
6. Commit

**Option B — git from this folder**

```powershell
cd "C:\Users\Nex-c\prepa-jedha\Fullstack\M08-ML_engineering\D02-Web_Dashboard"
git init -b main
git add covid.py requirements.txt Dockerfile .dockerignore .gitignore .streamlit assets src STREAMLIT-CLOUD.md README-STREAMLIT.md
git commit -m "COVID ward Streamlit dashboard"
git remote add origin https://github.com/YOUR_USER/covid-ward-dashboard.git
git push -u origin main
```

## 2. Deploy on Streamlit Cloud

1. Open [share.streamlit.io](https://share.streamlit.io)
2. Sign in with **GitHub**
3. **Create app**
4. Pick your repo and branch `main`
5. **Main file path:** `covid.py`
6. **App URL** (optional slug): e.g. `covid-ward`
7. **Deploy**

When build is green, you get a link like:

`https://covid-ward-xxxx.streamlit.app`

Share that URL.

## 3. Updates

After you change `covid.py`, push to GitHub — Streamlit rebuilds automatically (or click **Reboot** in the app admin).

## Notes

- Free tier needs a **public** GitHub repo
- Nurgling art: credit stays in the app footer (ManiakMonkey / DeviantArt)
- Data is the bundled CSV (~28k rows); no secrets required