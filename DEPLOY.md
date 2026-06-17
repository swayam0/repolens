# RepoLens — Deploy Guide (Wednesday)

## Backend → Railway (5 mins)

1. Go to railway.app → New Project → Deploy from GitHub
2. Select your `repolens` repo → set root to `/backend`
3. Add environment variables:
   - `GEMINI_API_KEY` = your Google Gemini API key
4. Deploy → copy the public URL (looks like `https://xxx.up.railway.app`)

---

## Frontend → Vercel (3 mins)

1. Go to vercel.com → New Project → Import GitHub repo
2. Set root directory to `frontend`
3. Deploy → your frontend is live at `xxx.vercel.app`

---

## Test the live product

```bash
# Index a repo
curl -X POST https://your-railway-app.up.railway.app/ingest \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/tiangolo/fastapi"}'

# Ask a question
curl -X POST https://your-railway-app.up.railway.app/query \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/tiangolo/fastapi", "question": "How does routing work?"}'
```

---

## Submission checklist

- [ ] Backend live on Railway
- [ ] Frontend live on Vercel
- [ ] Tested with at least 2 real repos
- [ ] Product brief submitted to Outskill
- [ ] Demo video recorded (1-2 min screen record)
- [ ] LinkedIn post with live URL
