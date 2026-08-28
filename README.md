# AI-Powered Semantic Matchmaking Platform

An MVP recommendation platform that matches people using both **deterministic
business rules** (gender/intent eligibility, blocking, dedupe) and
**semantic vector matching** (Groq-assisted profile understanding +
sentence embeddings + ChromaDB similarity search). Compatibility scores are
always computed by the Flask backend — never by an LLM.

## Architecture

```
React (Vite)  --REST-->  Flask
                            |
                 +----------+-----------+
                 |                      |
              SQLite                AI Services
        (users, profiles,        +-----+------+
         connections,            |            |
         messages, trust)      Groq     Embedding model
                                  |            |
                                  +-----+------+
                                        |
                                     ChromaDB
                              (vector similarity search)
```

- **React** — UI only. Forms, auth state, match/connection/chat display.
  Never talks to ChromaDB or computes scores.
- **Flask** — auth, profile management, AI orchestration, matching
  pipeline, connection requests, chat, validation.
- **SQLite (SQLAlchemy)** — system of record: users, profiles, interests,
  connection requests, connections, messages, profile trust.
- **ChromaDB** — vector index only, persisted locally to `data/chroma`.
  Retrieval/candidate-generation, never the source of truth.
- **Groq** — turns free-text bio/looking-for into structured JSON
  (interests, traits, values, lifestyle, desired-partner traits). Never
  asked for a compatibility number.
- **Embedding model** (`sentence-transformers`, local) — turns profile
  text into vectors for ChromaDB.
- **Face verification** (`opencv-contrib-python`, local) — a login security
  gate, separate from the matching/AI pipeline above. See
  [Face verification setup](#face-verification-setup).

The whole app is a single modular monolith. No Docker, no microservices.

## Project structure

```
backend/
  app/
    ai/            Groq client, embedding service, face verification service,
                    profile-quality analysis; models/ subfolder holds the
                    (gitignored) ONNX face models
    auth/           JWT decorators / current-user helpers
    matching/        eligibility filters, scoring formula, orchestration
    models/          SQLAlchemy models
    repositories/    profile repo (SQL) + vector repo (ChromaDB)
    routes/          Flask blueprints (auth, profile, matches, connections,
                      chats, photos)
    services/        profile CRUD, AI processing, indexing, connections, chat
    utils/           validation, typed error classes, shared serializers
  migrations/        Alembic migrations
  scripts/           download_face_models.py (one-time setup)
  tests/              pytest suite
frontend/
  src/
    pages/           Login, Register, ProfileForm (setup+edit), Matches,
                      MatchDetail, Requests, Connections, Chat
    components/       MatchCard, Avatar, WebcamCapture, PhotoUpload,
                      ProtectedRoute
    context/          AuthContext (JWT + user in localStorage)
    services/         thin axios wrappers per resource
data/
  app.db             SQLite database file
  chroma/             ChromaDB persistent store
  uploads/            uploaded profile photos (gitignored)
```

## Setup

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy ..\.env.example .env    # then fill in GROQ_API_KEY
python scripts\download_face_models.py   # one-time: fetches face verification models
flask db upgrade             # applies migrations, creates data/app.db
python run.py                # http://localhost:5000
```

### Frontend

```bash
cd frontend
npm install
copy .env.example .env       # VITE_API_BASE_URL=http://localhost:5000/api
npm run dev                  # http://localhost:5173
```

### Tests

```bash
cd backend
pytest -q
```

## Environment variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY`, `JWT_SECRET_KEY` | Flask/JWT signing secrets |
| `DATABASE_URL` | SQLite connection string |
| `GROQ_API_KEY`, `GROQ_MODEL` | Groq API auth + model name |
| `CHROMA_PERSIST_DIRECTORY` | Local path for ChromaDB storage |
| `EMBEDDING_MODEL` | sentence-transformers model name |
| `CORS_ORIGINS` | Allowed frontend origin(s) |
| `MATCH_WEIGHT_A_TO_B` / `MATCH_WEIGHT_B_TO_A` / `MATCH_WEIGHT_SHARED_INTERESTS` | Scoring weights (see below), must sum to 1.0 |
| `TOP_MATCHES_COUNT` | How many matches to return (default 5) |
| `CANDIDATE_POOL_SIZE` | Candidates pulled from ChromaDB before scoring |
| `UPLOAD_FOLDER` | Where uploaded profile photos are stored |
| `MAX_PHOTO_SIZE_BYTES` | Max upload size for a profile photo (default 5MB) |
| `FACE_DETECTOR_MODEL_PATH` / `FACE_RECOGNIZER_MODEL_PATH` | Paths to the two ONNX face-verification models |
| `FACE_MATCH_THRESHOLD` | SFace cosine-similarity match cutoff (default 0.363) |

No secrets are committed — see `.env.example`.

## How Groq is used

On profile save, `POST /api/profile/process-ai` sends the bio, interests,
and looking-for text to Groq and asks for **strictly structured JSON**:
interests, personality traits, values, lifestyle, desired-partner traits.
The response is schema-validated (`app/ai/schemas.py`); malformed output is
rejected without corrupting the stored profile, the failure is logged, and
`ai_processing_failed` is set so the user can retry. Groq is never asked to
output a compatibility percentage or decide who matches whom.

## How embeddings + ChromaDB are used

`app/ai/embedding_service.py` encodes two separate texts per user with a
local sentence-transformers model:

- **interest/self-description embedding** — bio + interests + AI-extracted
  traits/values/lifestyle
- **preference embedding** — looking-for text + AI-extracted desired-partner
  traits

Both vectors are upserted into ChromaDB (`app/repositories/vector_repository.py`)
with non-sensitive metadata (`user_id`, `gender`, `preferred_gender`,
`relationship_intent`, `status`) for pre-filtering. `POST /api/profile/reindex`
re-embeds and re-upserts after any profile edit so vectors never go stale.

## Matching pipeline

```
GET /api/matches
   |
   v
1. Hard eligibility filters (SQL, deterministic)
   - exclude self, inactive/incomplete profiles
   - respect both users' gender preferences
   - respect relationship-intent compatibility
   - exclude blocked/declined/already-connected/pending-request users
   |
   v
2. ChromaDB similarity search over the surviving candidate pool
   (retrieves top-N by preference-embedding similarity)
   |
   v
3. Mutual compatibility scoring (pure arithmetic, Flask)
   |
   v
4. Rank, return top 5
```

### Compatibility scoring formula

For users A (viewer) and B (candidate), all values are cosine similarities
of stored embeddings, rescaled to 0–100:

```
A→B preference match = similarity(A.preferenceVector, B.interestVector)   weight 0.45
B→A preference match = similarity(B.preferenceVector, A.interestVector)   weight 0.45
shared interest sim   = similarity(A.interestVector,  B.interestVector)   weight 0.10

compatibilityScore = round(
  0.45 * A→B + 0.45 * B→A + 0.10 * shared
)
```

Weights are configurable via env vars and documented in
`app/matching/scoring.py`. The calculation is pure math over stored
vectors — deterministic, reproducible, and never touches an LLM.

## Connection request flow

```
PENDING --accept--> ACCEPTED (creates a Connection, unlocks chat)
PENDING --decline-> DECLINED
PENDING --cancel--> CANCELLED (sender only)
```

Duplicate active (pending) requests between the same two users are
rejected. Only the receiver may accept/decline; only the sender may
cancel. Enforced in `app/services/connection_service.py`.

## Chat flow

Only users sharing an **ACCEPTED** `Connection` can read or send messages
(`app/services/chat_service.py`). Every message read/write re-checks that
the authenticated user is one of the two connection participants — a
`connectionId` alone is never sufficient. Messages persist in SQLite via
REST (`GET/POST /api/chats/<connection_id>/messages`); the frontend polls
for new messages. The service boundary is REST-only today but is isolated
enough that Socket.IO could be added later without touching business logic.

## Profile trust / quality

`app/ai/profile_quality.py` + the `ProfileTrust` model produce a
LOW/MEDIUM/HIGH signal from application-level facts: email verification,
profile completeness, bio quality/length, repetitive-content heuristics,
account age. Groq may assist with bio-quality analysis. This is explicitly
**not** identity verification — the system never claims to have confirmed
a user is a real person.

## Face verification setup

Registration captures a webcam photo, and login re-captures a live photo that
must match it before a token is issued — a **security gate**, not a trust
score. This is deliberately separate from "Profile trust / quality" above:
that signal never claims to verify identity, while this feature performs an
actual biometric comparison for authentication purposes.

**How it works**: `app/ai/face_service.py` uses two OpenCV DNN models (never
imported outside that file):
- **YuNet** (`cv2.FaceDetectorYN`) detects a face and rejects photos with zero
  or multiple faces.
- **SFace** (`cv2.FaceRecognizerSF`) produces a 128-dim embedding from the
  detected face and compares two embeddings via its own calibrated
  cosine-similarity `match()` method.

The registration embedding is stored on `User.face_embedding_json` (plain
JSON in SQLite — small fixed-size vector, not a ChromaDB concern). At login,
the live photo's embedding is compared against it; below
`FACE_MATCH_THRESHOLD` the login is rejected with a `face_mismatch` error,
**after** the password check (so a wrong password never leaks face-match
information about a valid account). Accounts with no enrolled photo
(pre-existing accounts, or a registration that was interrupted) can still log
in on password alone — the response's `faceEnrolled: false` flag tells the
frontend to route them to a mandatory one-time enrollment screen instead of
leaving the account permanently locked out.

**One-time setup** — download the two model files (~37MB total, not
committed to git):

```bash
cd backend
python scripts/download_face_models.py
```

This fetches `face_detection_yunet_2023mar.onnx` and
`face_recognition_sface_2021dec.onnx` from the OpenCV Zoo into
`app/ai/models/`. Re-running the script is a no-op if the files already
exist. Both registration and login now require camera permission in the
browser.

`FACE_MATCH_THRESHOLD` (default `0.363`, SFace's documented starting point)
should be tuned empirically against real users before relying on this in
anything beyond a demo/MVP context.

## API summary

```
POST   /api/auth/register
POST   /api/auth/photo    (multipart, enrolls/replaces the account's face photo)
POST   /api/auth/login    (multipart if the account has an enrolled photo)
GET    /api/auth/me

GET    /api/photos/<filename>   (public, serves uploaded profile photos)

GET    /api/profile
PUT    /api/profile
POST   /api/profile/process-ai
GET    /api/profile/ai-extraction
POST   /api/profile/reindex

GET    /api/matches
GET    /api/matches/<candidate_user_id>

POST   /api/connections
GET    /api/connections
POST   /api/connections/<id>/accept
POST   /api/connections/<id>/decline
POST   /api/connections/<id>/cancel

GET    /api/chats
GET    /api/chats/<connection_id>/messages
POST   /api/chats/<connection_id>/messages
```

All routes except register/login require a `Bearer` JWT. Ownership is
always resolved from the JWT identity, never from a client-supplied user id.

## Testing

`backend/tests/` covers:

- auth (registration, hashing, login, `/me`)
- matching eligibility (gender/intent filters, self-exclusion, blocked users)
- deterministic compatibility scoring
- connection request state transitions (accept/decline/cancel/duplicates)
- chat authorization (only connection participants can read/send;
  message validation; read-receipt marking)
- face verification (login with/without an enrolled face, mismatch
  rejection, password checked before face, photo upload validation,
  `photoUrl` present in serializers)

Run with `pytest -q` from `backend/`. Face-match unit tests mock the OpenCV
layer; real end-to-end face detection/matching was manually verified against
real photos over HTTP during development (see `FaceService.process_upload`
and `.matches`).

## Notable decisions

- **No Docker** by design, per project scope — runs natively with a venv
  and `npm`.
- **No WebSockets** yet — chat is REST + polling; the service layer is
  isolated so Socket.IO can be layered in later without a rewrite.
- Relationship-intent compatibility is a small explicit pairing table
  (`RelationshipIntent.COMPATIBLE_PAIRS`) rather than a generic matrix
  abstraction, since the pairing rules are fixed and few.
