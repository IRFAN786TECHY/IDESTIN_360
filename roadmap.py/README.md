# Pathwise — Campus Placement Platform

A full-stack college placement preparation platform built with **React + Tailwind CSS + Framer Motion**, **Python FastAPI**, and **PostgreSQL**.

## Features
- **Personalized Roadmap Generator**: 14 specialized career domains, 4 durations (30 / 60 / 90 / Custom 14–180 days), 3 skill levels, and 4 daily time commitments.
- **4-Phase Curriculum**:
  - `PHASE 01 – FOUNDATION` (Day 1–15)
  - `PHASE 02 – SKILL DEVELOPMENT` (Day 16–40)
  - `PHASE 03 – PRACTICAL PROJECTS` (Day 41–65)
  - `PHASE 04 – PLACEMENT PREPARATION` (Day 66–90)
- **Daily Learning Details**: Unique topic, learning objectives, practical coding exercises, interview questions, mini assignment, resources, study notes, and completion tracking.
- **Placement Modules**:
  1. Daily Coding Challenge + Code Scratchpad
  2. Technical Interview Questions (searchable, difficulty-filtered)
  3. HR Interview Preparation (STAR framework + saved drafts)
  4. Aptitude Practice (Quantitative, Logical, Verbal MCQ quizzes)
  5. Resume Preparation Checklist + XYZ Impact Bullet Builder
  6. Domain Project Suggestions + Build Status Tracking
  7. Timed Mock Interview Simulator + Session History
  8. Dynamic Placement Readiness Score (0–100) + Weekly Progress Chart + Circular Progress Indicator
  9. Daily Motivational Quote
  10. Real Multi-Page PDF Export (`GET /api/roadmaps/{id}/pdf`)

## Setup & Running Locally

### 1. Backend (FastAPI + PostgreSQL)
1. Copy `backend/.env.example` to `backend/.env` and set your PostgreSQL credentials:
   ```env
   DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/pathwise
   JWT_SECRET=your-secret-key
   CORS_ORIGINS=http://localhost:5173
   ```
2. Create the database and tables:
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe init_db.py
   ```
3. Start the FastAPI server on `http://localhost:8000`:
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host localhost --port 8000
   ```

### 2. Frontend (React + Vite + Tailwind CSS)
1. `frontend/.env` configures `VITE_API_URL=/api` and `VITE_API_PROXY_TARGET=http://localhost:8000`.
2. Start the Vite dev server on `http://localhost:5173`:
   ```powershell
   cd frontend
   npm run dev
   ```
Open `http://localhost:5173`.
