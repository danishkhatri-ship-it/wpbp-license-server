# License Server Deploy Kaise Karein

## Option 1: Railway (Free — Recommended)
1. railway.app pe jao — free account banao
2. "New Project" → "Deploy from GitHub"
3. Ya seedha: railway.app/new → "Empty Project" → "Add Service" → "GitHub Repo"
4. Environment variable add karo:
   ADMIN_TOKEN = apna-secret-password-yahan

## Option 2: Render (Free)
1. render.com pe jao
2. "New Web Service" → GitHub se connect karo
3. Build Command: pip install -r requirements.txt
4. Start Command: gunicorn server:app
5. Environment: ADMIN_TOKEN = apna-secret-password

## Option 3: Apna VPS
pip install flask gunicorn
ADMIN_TOKEN=secret123 gunicorn server:app --bind 0.0.0.0:5000

## Admin Panel
Deploy hone ke baad:
https://your-server.railway.app/admin

## API Endpoints
POST /verify          — App yahan verify karta hai
GET  /admin/keys      — Sari keys dekho
POST /admin/generate  — Nayi key banao
POST /admin/revoke    — Key band karo
POST /admin/reset     — HW ID reset karo (user PC change kare)
