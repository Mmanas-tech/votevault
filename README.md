# VoteVault - Secure Campus Elections Platform

VoteVault modernizes campus elections with a cinematic frontend, MFA voter verification, encrypted vote flow, blockchain vote anchoring, and admin controls for operations and audits.

## Features
- React + Vite cinematic landing and voting experience
- OTP and biometric verification before vote submit
- RSA-OAEP encrypted vote payloads, hash anchored on Ethereum-compatible chain
- FastAPI backend with MongoDB, Redis, Socket.IO, and Celery
- Fraud controls: rate limiting, anomaly scoring, suspicious event stream
- Admin dashboard pages for elections, candidates, voters, and audits

## Prerequisites
- Node.js 20+
- Python 3.11+
- Docker + Docker Compose
- MongoDB 7 (if not using compose service)
- Ganache (if running blockchain outside compose)

## Quick Start (Docker Compose)
1. `cd votevault`
2. `cp backend/.env.example backend/.env`
3. `docker compose up --build`

App endpoints:
- Frontend: http://localhost
- API: http://localhost/api
- Health: http://localhost/health
- FastAPI docs: http://localhost/docs

## Manual Setup
### Backend
1. `cd backend`
2. `python -m venv .venv`
3. Activate virtual environment
4. `pip install -r requirements.txt`
5. Create RSA keypair for JWT at `backend/keys/private.pem` and `backend/keys/public.pem`
6. `cp .env.example .env` and edit values
7. `uvicorn main:app --reload --host 0.0.0.0 --port 8000`

### Frontend
1. `cd frontend`
2. `npm install`
3. `npm run dev`

### Celery
1. `cd backend`
2. `celery -A celery_app worker --loglevel=INFO`

## Smart Contract Deployment
1. Start Ganache at chainId `1337`
2. Install deploy dependencies: `pip install py-solc-x web3 eth-account`
3. Set `WEB3_PROVIDER_URL`, `ADMIN_WALLET_PRIVATE_KEY`, and `CHAIN_ID`
4. Run: `python blockchain/scripts/deploy.py`
5. Copy deployed contract address into `backend/.env` as `CONTRACT_ADDRESS`

## Environment Variables
See `backend/.env.example` for full reference.

| Variable | Purpose |
|---|---|
| SECRET_KEY | App secret material |
| FERNET_SECRET_KEY | Encryption key for OTP/embedding at rest |
| MONGO_URI | Mongo connection string |
| REDIS_URL | Redis URL |
| JWT_PRIVATE_KEY_PATH | RS256 private signing key |
| JWT_PUBLIC_KEY_PATH | RS256 public verify key |
| WEB3_PROVIDER_URL | Chain RPC endpoint |
| CONTRACT_ADDRESS | ElectionVault deployed contract |

## API Documentation
FastAPI OpenAPI docs are available at `/docs` after backend boot.

## ML Setup
- Face embeddings: DeepFace Facenet512 with retinaface detector
- Fraud scoring: IsolationForest + optional autoencoder reconstruction

Run placeholder ML warmup by starting backend once; models initialize on startup.

## Kaggle Datasets
- CelebA reference: `jessicali9530/celeba-dataset`
- Fraud pattern reference: `mlg-ulb/creditcardfraud`

Download with Kaggle CLI:
1. `pip install kaggle`
2. Set API token in `~/.kaggle/kaggle.json`
3. `kaggle datasets download -d jessicali9530/celeba-dataset`
4. `kaggle datasets download -d mlg-ulb/creditcardfraud`

## Security Architecture
- Client submits OTP and biometric proofs before voting.
- Server mints elevated JWT claims (`mfa_complete`, `biometric_verified`).
- Vote payload encrypted with election public key (RSA-4096 OAEP).
- Only ciphertext hash goes on-chain (no identity, no plaintext vote).
- `votes` collection stores no voter identity field.
- Audit identifiers are hashed before storage.

## Result Decryption Flow
1. Admin closes election.
2. Admin submits private election key to reveal endpoint.
3. Server decrypts ciphertext votes in-memory.
4. Tally computed and cross-verified with on-chain total.
5. Election status moves to `results_published`.

## Scripts
- Seed DB: `python backend/scripts/seed_db.py`
- Generate WebP placeholders: `python scripts/generate_placeholder_frames.py`

## Contribution Guidelines
1. Create feature branch from `main`
2. Keep security-sensitive changes small and reviewable
3. Add tests for routers/services changed
4. Run lint/build before PR
5. Include migration notes for schema changes
