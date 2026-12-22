# FreshVision AI — Intelligent Food Freshness Detection & Quality Inspection System

A full-stack **Python Flask**, **SQLite**, **OpenCV**, **PyTorch / CLIP**, **HTML/CSS/JavaScript** web application for validating, identifying, and inspecting fruits and vegetables via **Image Upload** and **Live Camera Detection**.

---

## Core Architecture (No Fake or Random Predictions)

Every uploaded image and live camera capture passes through the **same 3-stage backend pipeline** (`classifier.py` + `app.py`):

1. **Stage 0 — Image Integrity & Quality Validation (Pillow + OpenCV)**
   - Verifies actual file bytes (rejects renamed non-images, empty files, corrupted files, unsupported formats).
   - Enforces file size (≤ 5 MB) and resolution bounds (80–8000 px).
   - Detects blank/solid-color images (grayscale std dev), severely dark or overexposed shots, and blurry/out-of-focus photos (Laplacian variance).
2. **Stage 1 — Non-Produce Rejection & Food Identification (OpenAI CLIP)**
   - Balanced coarse gate (**5 produce vs. 5 non-produce super-prompts**).
   - Fine-grained comparison across **45+ fruits & vegetables** vs. **30 explicit non-produce classes** (humans, selfies, pets/animals, vehicles, phones, laptops, buildings, cooked meals, packaged goods, screenshots, documents, furniture, flowers, blank walls).
   - Rejects unrelated objects **before** freshness analysis with:
     `Invalid Image! Please upload an image of a fruit or vegetable.`
   - Rejects ambiguous/low-confidence photos with:
     `Unable to identify the food item. Please try another image.`
3. **Stage 2 — Conditioned Freshness Analysis & Surface Metrics**
   - Runs a balanced 3-class prompt ensemble (**Fresh**, **Moderate**, **Visibly Spoiled**) conditioned on the detected food item.
   - Computes OpenCV HSV + LAB surface inspection metrics (`sharpness_score`, `vibrant_ratio_pct`, `dark_ratio_pct`, `brown_dull_ratio_pct`, `avg_brightness_pct`, `avg_saturation_pct`).
   - Generates food-specific observations, storage guidance, preservation suggestions, and clearly labelled **estimated shelf-life** ranges.

> **Food Safety Disclaimer:** Visual AI inspection cannot detect internal decay, bacteria, or odors. Always inspect food directly using sight, smell, and texture before consuming.

---

## Key Features

- **Strict Produce Validation** (backend + frontend, never relying on frontend alone)
- **Live Camera Detection** (`/camera`) using browser `getUserMedia` with:
  - Live viewfinder + alignment guide + scanning animation
  - **Start Camera**, **Capture Image**, **Analyze Capture**, **Retake**, **Switch Camera** (front/rear on mobile), and **Stop Camera**
  - Automatic camera track shutdown on stop, page leave, or tab switch
  - Graceful handling of permission denial, missing cameras, camera-in-use, and non-HTTPS contexts
- **Automatic Food Identification** (45+ supported fruits and vegetables, optional hint dropdown)
- **Fresh / Moderate / Visibly Spoiled Classification** with full class probability breakdown
- **Storage, Preservation & Estimated Shelf-Life Guidance**
- **Downloadable Scan Reports** (printable HTML & structured JSON per scan) + **CSV Export** of filtered history
- **Dashboard & Admin Panel** with statistics, top inspected foods, AI engine status, user management, and scan moderation
- **Security Hardening**: salted password hashing, session rotation, CSRF validation (form + `X-CSRF-Token` header for AJAX), private image serving (`/uploads/<filename>`), CSV formula neutralization, security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`)

---

## Windows Installation & Run Instructions

```powershell
cd "C:\Users\pavan\OneDrive\Desktop\Fresh-Vision-ai"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Open: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

- **Live Camera** works automatically on `http://127.0.0.1:5000` / `http://localhost:5000` in development. In production deployment, serve over **HTTPS** so browsers allow `navigator.mediaDevices.getUserMedia`.
- **First AI Scan:** On the very first scan, Hugging Face downloads `openai/clip-vit-base-patch32` (~600 MB) and caches it locally under your user cache directory for fast subsequent scans.
- **Starter Admin Account (local only):** `admin@freshvision.local` / `Admin@12345` — override via `.env` (copy `.env.example` to `.env`).
- **Existing SQLite databases** are migrated automatically (`database.py`) to add the new columns without losing existing scan records. Legacy demo rows remain clearly marked as `Legacy Demo`.
