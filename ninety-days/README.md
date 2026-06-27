# 90 Days Tracker

A minimal, dark-mode 90-day challenge tracker. Check in every night after **8:30 PM** to mark the day complete.

## Features
- Live clock — turns amber at 8:30 PM when check-in unlocks
- Toggle checkbox for today (locked before 8:30 PM)
- 90-cell grid showing done / today / missed / future days
- Streak counter, progress bar, stats
- Reset challenge anytime

## Deploy to Render.com

1. Push this folder to a GitHub repo
2. Go to [render.com](https://render.com) → **New → Web Service**
3. Connect your GitHub repo
4. Set these values:
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `bash start.sh`
5. Click **Deploy**

> ⚠️ Render free tier uses ephemeral storage — your data resets on each deploy/restart.
> To persist data, add a **Render Disk** (paid) or connect a **PostgreSQL** database.

## Run locally

```bash
pip install flask flask-cors gunicorn
python app.py
```

Open http://localhost:5000
