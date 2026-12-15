# EdgeBioGate

Self-hosted biometric access control with face recognition, anti-spoofing, QR/barcode validation, and ESP32 integration.

## System Requirements
- OS: Ubuntu 22.04 / 24.04 LTS, Debian 12, or Windows WSL2
- CPU / RAM: 4+ CPU cores (AVX2 recommended), 4+ GB RAM (8 GB recommended)
- Software: Docker Engine 24+ and Docker Compose v2+

## Architecture Flow
ESP32 / Camera Client -> Nginx (:80) -> FastAPI + InsightFace + Anti-Spoof -> PostgreSQL (pgvector), plus Next.js Dashboard.

## Quick Start (Docker Compose)
1. `git clone https://github.com/elnurabushov/edge-bio-gate.git && cd edge-bio-gate`
2. `cp .env.example .env` and set `APP_ENV`, `DB_HOST`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `JWT_SECRET`, `EXTERNAL_SYNC_URL`, `EXTERNAL_SYNC_TOKEN`.
3. `docker compose up -d --build`
4. Open API docs at `http://localhost/docs` and log in with `admin` / `admin123` (change immediately in production).

## API Test (curl)
`curl -X POST http://localhost/api/verify -H 'Content-Type: application/json' -d '{"device_id":"esp32-gate-01","qr_code":"SAMPLE-QR-001"}'`

## Manual Setup (Without Docker)
`sudo apt update && sudo apt install -y python3-pip python3-venv nodejs npm nginx postgresql libgl1 libglib2.0-0 build-essential g++`

## License
MIT


> **Note:** On first startup, InsightFace may download model weights (such as `buffalo_l`) over the internet, which can take 1–2 minutes before the first recognition request completes.
