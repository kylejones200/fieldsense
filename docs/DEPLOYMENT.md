# Deployment Guide

## GitHub Pages (Frontend Only)

You can host the static frontend on GitHub Pages, but you'll need to host the API separately.

### Steps:

1. **Move the frontend to `docs/` folder** (already done - see `docs/index.html`)

2. **Enable GitHub Pages**:
   - Go to your repo Settings → Pages
   - Select source: "Deploy from a branch"
   - Branch: `main` (or your default branch)
   - Folder: `/docs`
   - Click Save

3. **Host the API** (see options below)

4. **Update API URL** in the frontend:
   - Users can configure the API URL in the UI
   - Or edit `docs/index.html` and set a default API URL

## Free API Hosting Options (No Docker Required)

### Option 1: Railway (Recommended - Easiest)

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repo
5. Railway will auto-detect Python
6. Add environment variable: `OPENAI_API_KEY=your-key`
7. Railway will deploy automatically
8. Get your API URL (e.g., `https://your-app.railway.app`)

**No Dockerfile needed!** Railway runs Python directly.

### Option 2: Render

1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "New Web Service"
4. Connect your GitHub repo
5. Settings:
   - Build Command: `pip install -r requirements-api.txt && pip install -e .`
   - Start Command: `uvicorn fieldsense.api.app:app --host 0.0.0.0 --port $PORT`
6. Add environment variable: `OPENAI_API_KEY`
7. Deploy

### Option 3: Fly.io

1. Install flyctl: `curl -L https://fly.io/install.sh | sh`
2. Run: `fly launch`
3. Follow prompts
4. Set: `fly secrets set OPENAI_API_KEY=your-key`
5. Deploy: `fly deploy`

### Option 4: Vercel (Serverless Functions)

Requires converting FastAPI to serverless functions. More complex but free tier available.

## Local Development

```bash
# Install dependencies
pip install -r requirements-api.txt
pip install -e .

# Set API key
export OPENAI_API_KEY=your-key

# Run API
python examples/run_api.py

# Open frontend
open docs/index.html
# Or serve with: python -m http.server 8080 -d docs
```

## CORS Configuration

The FastAPI app already has CORS enabled for all origins. If you need to restrict it:

Edit `fieldsense/api/app.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-username.github.io"],  # Your GitHub Pages URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Environment Variables

For API hosting, you need:
- `OPENAI_API_KEY` - Your OpenAI API key (required)

Optional:
- `ENVIRONMENT=production`
- `LOG_LEVEL=INFO`

## Quick Start Checklist

- [ ] Frontend in `docs/` folder ✓
- [ ] GitHub Pages enabled
- [ ] API hosted on Railway/Render/etc.
- [ ] API URL configured in frontend
- [ ] CORS configured (if needed)
- [ ] Environment variables set

## Testing

1. Test API locally: `curl http://localhost:8000/health`
2. Test frontend locally: Open `docs/index.html` in browser
3. Test with hosted API: Update API URL in frontend

## Troubleshooting

**CORS Errors:**
- Make sure CORS middleware is configured in `fieldsense/api/app.py`
- Check that your API URL is correct

**API Not Responding:**
- Check API logs on your hosting platform
- Verify `OPENAI_API_KEY` is set
- Test API health endpoint

**Frontend Can't Connect:**
- Verify API URL is correct
- Check browser console for errors
- Ensure API is running and accessible

