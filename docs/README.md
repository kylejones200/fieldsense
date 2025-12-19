# GitHub Pages Deployment

This folder contains the static frontend for GitHub Pages deployment.

## Quick Setup

1. **Enable GitHub Pages**:
   - Go to your repo → Settings → Pages
   - Source: "Deploy from a branch"
   - Branch: `main` (or your default)
   - Folder: `/docs`
   - Save

2. **Host the API** (choose one):
   - [Railway](https://railway.app) - Easiest, no Docker needed
   - [Render](https://render.com) - Free tier available
   - [Fly.io](https://fly.io) - Good for Python apps

3. **Configure API URL**:
   - Users can enter the API URL in the UI
   - Or edit `index.html` to set a default

## Files

- `index.html` - Main frontend interface
- `DEPLOYMENT.md` - Detailed deployment guide

## How It Works

1. Frontend (this folder) → Hosted on GitHub Pages (free, static)
2. API → Hosted on Railway/Render/etc. (free tier available)
3. Frontend calls API → Works via CORS

No Docker needed! 🎉

