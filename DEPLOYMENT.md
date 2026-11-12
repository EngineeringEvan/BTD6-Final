# Deployment & Online Publishing Guide (Requirement 7c Extra Credit)

This project provides multiple zero-configuration paths to host and publish the website and database online for Extra Credit Requirement 7c (+6%).

---

## Option 1: Instant Local Tunneling with ngrok / Cloudflare Tunnel (Recommended for Demo)
If you are running the database and Flask app on your laptop or presentation machine, you can publish a live public HTTPS URL in 10 seconds:

```bash
# 1. Start your Flask application
python app.py

# 2. In another terminal, run ngrok (or localtunnel)
ngrok http 5000
```
This generates a live public URL (e.g. `https://random-subdomain.ngrok-free.app`) that the grading instructor or classmates can immediately visit on their phone or laptop.

---

## Option 2: 1-Click Docker Compose
Run both the MySQL database and the Flask web GUI containerized:

```bash
docker compose up -d --build
```
- Web Application: `http://localhost:5000`
- MySQL Database: `localhost:3306`
- Data automatically persists in Docker named volume `mysql_data`.

---

## Option 3: Deploy Online to Cloud (Render / Railway / Fly.io)

### Free Deployment on Render (Web + MySQL):
1. **Push your code to GitHub:**
   ```bash
   git push -u origin main
   ```
2. Go to [Render.com](https://render.com) and create a free account.
3. **Deploy Free PostgreSQL or MySQL database** on Render or Aiven / PlanetScale.
4. **Deploy Web Service:**
   - Link your GitHub repository `https://github.com/EngineeringEvan/BTD6-Final`.
   - Set Build Command: `pip install -r requirements.txt`
   - Set Start Command: `python app.py`
   - Add Environment Variables:
     - `DB_HOST`: Your cloud database host
     - `DB_PORT`: `3306`
     - `DB_USER`: Your cloud database username
     - `DB_PASSWORD`: Your cloud database password
     - `DB_NAME`: `bloons_td6_db`
5. Render assigns you a free public HTTPS domain: `https://btd6-final.onrender.com`.
