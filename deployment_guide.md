# Deployment Guide: Going Live 🚀

I have prepared your code for a "Hybrid" hosting setup:
1. **Backend (Python/Flask + Sync Agent)** on **Render.com**.
2. **Frontend (Dashboard)** on **Vercel.com**.

---

## Step 0: Set up the Cloud Database (Neon) 🗄️

1.  Go to [Neon.tech](https://neon.tech/) and create a free account.
2.  Create a new project (e.g., `AquaConnect`).
3.  Copy the **Connection String** (it starts with `postgres://...`).
4.  Add this string to your local `.env` file as `DATABASE_URL=...`.
5.  (Now your local and live systems will share the same history!)

---

## Step 1: Deploy the Backend (Render)

1. **Upload to GitHub**: Create a new private repository on GitHub and push all your files there.
2. **Create Render Service**:
   - Go to [dashboard.render.com](https://dashboard.render.com) and click **New > Web Service**.
   - Connect your GitHub repository.
   - **Environment**: Python
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `bash start.sh`
3. **Set Environment Variables**:
   - In Render, go to the **Environment** tab.
   - Add `PINATA_JWT` (from your `.env` file).
   - Add `DATABASE_URL` (the connection string from Neon).
   - Add `PORT` (set it to `10000` or leave blank, Render handles it).
4. **Copy your URL**: Once deployed, Render will give you a URL like `https://aqua-backend-xyz.onrender.com`. **Copy this.**

---

## Step 2: Deploy the Frontend (Vercel)

1. **Update `index.html`**:
   - Open `frontend/index.html`.
   - On line 203, update the `BACKEND_URL` with your **Render URL** from Step 1.
   ```javascript
   const BACKEND_URL = "https://your-aqua-backend.onrender.com"; 
   ```
   - Save and push the change to GitHub.
2. **Connect to Vercel**:
   - Go to [vercel.com](https://vercel.com) and click **Add New > Project**.
   - Import your GitHub repo.
   - **Root Directory**: Select the `frontend` folder.
   - Click **Deploy**.

---

## Step 3: Update your IoT Device

1. Open `device/esp8266.ino` in your Arduino IDE.
2. Update line 10 with your **Render URL**:
   ```cpp
   const char* serverUrl = "https://your-aqua-backend.onrender.com/data";
   ```
3. Upload the code to your ESP8266.

---

## Why this works:
- **Render** runs your Flask API AND the `blockchain_sync.py` script in the background simultaneously using the `start.sh` script I created.
- **Vercel** provides a lightning-fast global URL for your dashboard.
- Your **IoT Device** sends data to the cloud, and your dashboard pulls it from there!
