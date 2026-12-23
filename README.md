# Sentinel — Multimodal Behavioural Security System

Sentinel is a full-stack research prototype for continuous, risk-adaptive user verification using keystroke dynamics and mouse interaction patterns. A per-user behavioural profile is built from trusted interaction samples. New interaction windows are evaluated for anomalies and assigned a dynamic risk score; high-risk results trigger an additional TOTP verification step.

> **Prototype scope:** Sentinel is an educational research prototype, not a production identity provider or validated biometric system. It does not capture typed characters, passwords or clipboard contents. The browser derives timing and movement statistics and sends only aggregate features to the API. TOTP secrets are stored locally in SQLite in plaintext for this prototype; do not expose it to the public internet.

## Capabilities

- Keystroke timing: inter-key intervals, key-hold duration, timing variability.
- Mouse behaviour: movement velocity, direction changes, click cadence, path efficiency and idle ratio.
- Per-user baseline with a minimum of three trusted samples; eight samples recommended.
- Robust median/MAD anomaly scoring plus an Isolation Forest component after eight baseline samples.
- Dynamic risk policy: 0–29 trusted, 30–64 caution, 65–100 step-up verification.
- TOTP step-up workflow using an authenticator app.
- SQLite profile and verification-event persistence.
- React dashboard with risk history, modality deviation and workflow controls.
- FastAPI backend with automated backend and frontend checks through GitHub Actions.

## Architecture

React capture layer → aggregate feature extraction → FastAPI → per-user profile → robust deviation scoring + Isolation Forest → risk policy → continue / monitor / TOTP step-up.

## Stack

React, Vite, Recharts, Python, FastAPI, scikit-learn, NumPy, PyOTP, SQLite and pytest.

## Run locally

Prerequisites: Python 3.10+ and Node.js 20+.

### 1. Start the backend

```bash
git clone https://github.com/Thanmay512005/Multi-modal-behavior-security-system.git
cd Multi-modal-behavior-security-system

cd backend
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://localhost:8000 and its interactive documentation is at http://localhost:8000/docs.

### 2. Start the frontend

Open a second terminal in the repository:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally http://localhost:5173). The Vite development server proxies `/api` requests to the FastAPI backend on port 8000.

## Use

1. Create a profile with a unique user ID and display name.
2. Choose Enrol baseline and complete at least three 20-second captures; eight are recommended.
3. Choose Verify session and capture a new interaction window.
4. Review risk score, keyboard and pointer deviations, and event history.
5. When the risk score reaches 65, configure an authenticator app and enter its current TOTP code.

During capture, type naturally and move/click the mouse. Do not enter sensitive information. Raw key values are not recorded. Pointer coordinates remain in browser memory and are reduced to aggregate features before transmission.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | API health |
| GET | /api/users | List profiles |
| POST | /api/users | Create profile |
| POST | /api/enroll | Store trusted feature sample |
| POST | /api/verify | Score current interaction |
| POST | /api/step-up/setup | Generate TOTP secret |
| POST | /api/step-up/confirm | Verify TOTP code |
| GET | /api/events/{user_id} | Verification history |

## Model and limitations

The risk engine compares each feature to the enrolled user's median, scaled by median absolute deviation (MAD) with a floor to reduce instability on small baselines. Weighted deviations form the statistical risk component. After eight samples, an Isolation Forest adds an anomaly component. The result is bounded to 0–100.

The thresholds are prototype policy settings, not calibrated security guarantees. A real deployment requires representative datasets, cross-validation, false-accept/false-reject analysis, accessibility evaluation, adversarial testing, encrypted secret storage, authentication, authorization, rate limiting, TLS, secure cookies and retention controls. Browser scheduling, hardware, user fatigue and accessibility tools can change interaction signals. Scores are risk indicators, not proof of identity.

## Tests

```bash
cd backend
# Activate the virtual environment created above, then:
pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

The frontend production build can be checked with:

```bash
cd frontend
npm install
npm run build
```

## Project layout

```text
backend/app/       FastAPI routes, feature validation, storage and risk model
backend/tests/     Model and schema tests
frontend/src/      React dashboard and browser-side feature extraction
.github/workflows/ci.yml Automated backend and frontend checks
```

Built to demonstrate continuous authentication, behavioural biometrics, anomaly detection and risk-based access control.
