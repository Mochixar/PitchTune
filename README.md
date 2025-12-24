# PitchTune — Vocal Identification and Visualization

[![CI status](https://github.com/Mochixar/PitchTune/actions/workflows/ci.yml/badge.svg)](https://github.com/Mochixar/PitchTune/actions/workflows/ci.yml)  
[![Publish Docker Images](https://github.com/Mochixar/PitchTune/actions/workflows/publish.yml/badge.svg)](https://github.com/Mochixar/PitchTune/actions/workflows/publish.yml)

PitchTune is a high-fidelity Voice Identification and Visualization platform with a Next.js 15 frontend and a FastAPI backend.

> Replace `<OWNER>/<REPO>` in the badges above with your GitHub repository path to enable live status badges.

## Backend

Python service using Librosa for MFCC feature extraction and SciPy for cosine similarity speaker matching.

```powershell
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --port 8000
```

Health check:

```powershell
Invoke-WebRequest -Uri http://localhost:8000/profiles -UseBasicParsing
```

Generate test audio:

```powershell
python backend/generate_test_audio.py
```

Supervisor (Windows):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_backend.ps1
```

## Frontend

React 3D visualization with react-three-fiber and cyberpunk dark mode styling.

```powershell
cd frontend
npm install
npm run dev
```

Visit http://localhost:3000 to see the PitchTune dashboard.

Docker quick start:

```powershell
# build and run both services
docker compose up --build -d
# health-check
Invoke-WebRequest -Uri http://localhost:8000/profiles -UseBasicParsing
# stop
docker compose down --volumes --remove-orphans
```

Or use the helper script (checks Docker, starts, waits for health, opens UI):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_with_docker.ps1
# to also follow logs:
# powershell -ExecutionPolicy Bypass -File scripts\start_with_docker.ps1 -FollowLogs
```

CI:

A GitHub Actions workflow is included at `.github/workflows/ci.yml` that builds both services and runs the integration test on push/pull request.

## API Endpoints

- `POST /profiles` - Create speaker profile (form-data: user_id, audio file)
- `POST /identify` - Identify speaker (form-data: audio file)
- `GET /profiles` - List all stored profiles

## Architecture

- **Backend**: FastAPI + Librosa + SciPy (`PitchTuneProfiler`)
- **Frontend**: Next.js 15 + React Three Fiber (VocalNebula 3D component)
- **3D Mesh**: Icosahedron deforming in real-time based on frequency data (FFT)
- **Visual Style**: Cyberpunk/Dark mode with neon cyan and magenta accents
