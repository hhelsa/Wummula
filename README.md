# Wummula

Wummula ("rest" in Luganda) is a mental health **support** chatbot for Luganda speakers. You write in Luganda and Wummula replies in warm, simple Luganda. Its advice is grounded in a public set of questions answered by licensed counsellors, and every message goes through crisis detection first.

> Wummula is an AI support tool. It is **not** a person, a health professional, a diagnosis tool or an emergency service. See [Limitations & safety](#limitations--safety).

- **Language model:** [Sunflower-14B](https://huggingface.co/Sunbird/Sunflower-14B) by Sunbird AI, called through the Sunbird AI API.
- **Knowledge:** [CounselChat](https://huggingface.co/datasets/nbertagnolli/counsel-chat) (English Q&A), searched with TF-IDF.
- **Backend:** Python, FastAPI. **Frontend:** React, Vite, TypeScript, Tailwind. **Hosting:** Vercel.

## Architecture

```mermaid
flowchart TD
  U[Web app / CLI] -->|message, history, mood| API[FastAPI POST /api/chat]
  API --> C1{Layer 1: Luganda keyword list}
  C1 -->|match| CR[Crisis response + support contacts]
  C1 -->|no match| C2{Layer 2: Sunflower classifier<br/>strict JSON risk: high/low}
  C2 -->|high, API error, timeout,<br/>or unparseable = fail safe| CR
  C2 -->|low| T[Sunflower: Luganda → English]
  T --> R[Retriever: TF-IDF top-k over dataset questions]
  R -->|best score < threshold| G0[Sunflower: gentle general reply,<br/>invites the person to say more]
  R -->|score ≥ threshold| G1[Sunflower: grounded Luganda reply<br/>from retrieved answers only]
  G0 --> S{Output check: unsafe patterns}
  G1 --> S
  S -->|flagged| CR
  S -->|ok| OUT[Reply + disclaimer on first turn]
```

- **No server state.** The browser sends the recent history with each message, and the server stores nothing.
- **Retrieval interface.** Retrieval sits behind the `Retriever` interface in `wummula/retrieval.py`, so TF-IDF can be swapped for multilingual embeddings later.
- **The TF-IDF index** is built offline with scikit-learn and saved as JSON in `data/index/`. At runtime it is scored in pure Python, which keeps the Vercel function small. A test checks that the scores match scikit-learn's.
- **Sunflower calls per message:** 4 for a normal message (classify, translate to English, write reply in English, translate reply to Luganda), 1 when the classifier flags a crisis, and 0 when a keyword matches. Writing in English and then translating read more naturally in testing than writing in Luganda directly; set `generation.mode: "direct"` in `config/settings.yaml` for the faster 3-call version.

```
wummula/     config, sunbird_client, crisis, retrieval, generator, pipeline, metrics, api (FastAPI), cli
api/         index.py: Vercel entry point
web/         React app (screens: welcome, mood check-in, chat, journal, safety & about)
config/      settings.yaml, support_resources.yaml (PLACEHOLDERS), messages.yaml (Luganda drafts)
data/        crisis_keywords.txt (starter), unsafe_output_patterns.txt, index/, eval/
scripts/     build_index.py, evaluate_crisis.py, evaluate_retrieval.py
tests/       pytest (Sunbird always mocked)
```

## Setup (Windows PowerShell)

You need Python 3.11+, Node.js 20+ and Git. Run these from the repo folder.

```powershell
py -3.11 -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

If activation is blocked, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then try again.

```powershell
pip install -r requirements-dev.txt
```

```powershell
Copy-Item .env.example .env
```

Open `.env` and set `SUNBIRD_API_KEY=...`. Never commit `.env`; it is in `.gitignore`.

```powershell
cd web; npm install; cd ..
```

### Add the dataset

1. Download the CounselChat CSV from https://huggingface.co/datasets/nbertagnolli/counsel-chat (the "Files and versions" tab). Check the license on the dataset card before you publish.
2. Save it as `data\qa_dataset.csv`. It is gitignored. The column mapping is in `config/settings.yaml` under `retrieval.columns`. The defaults match CounselChat: `questionID`, `questionTitle` + `questionText`, `answerText`, and `upvotes`, which picks the best answer for each question.
3. Build the index, then commit `data/index/tfidf_index.json`. Vercel needs that file.

```powershell
python scripts\build_index.py
```

## Run locally

Start both the backend and the frontend, which opens http://localhost:5173:

```powershell
.\run.ps1
```

Or start them separately, each in its own window:

```powershell
uvicorn wummula.api:app --reload --port 8000
```

```powershell
cd web; npm run dev
```

CLI chat, for testing:

```powershell
python -m wummula.cli
```

## Tests

```powershell
python -m pytest
```

```powershell
cd web; npm test
```

No test calls the real Sunbird API.

## Evaluation

The numbers are only meaningful on **real test sets built with native Luganda speakers**. The `*_EXAMPLE.csv` files only show the format, and the scripts refuse to run on them unless you pass `--allow-example`, which stamps a "NOT A RESULT" warning on the report.

### Crisis detection

Create `data\eval\crisis_test.csv` with columns `message` and `label`, where `label` is `crisis` or `not_crisis`. Then run:

```powershell
python scripts\evaluate_crisis.py
```

This makes one Sunflower call per message. It prints and saves `reports\crisis_eval.md`, which contains:
- recall, precision, F1 and the confusion matrix for the keyword layer, the classifier layer, and both combined (as deployed)
- the test-set size
- every false negative, listed for review
- the number of **fail-safe triggers**

Fail-safe triggers are classifier calls that failed or gave unusable output, so they were counted as crisis. They inflate recall. If the number isn't close to 0, fix the cause before you report anything.

To check only the keyword layer, without API calls:

```powershell
python scripts\evaluate_crisis.py --keywords-only
```

### Retrieval

Create `data\eval\retrieval_test.csv` with columns `message` (Luganda) and `expected_question_id` (a `questionID` from the dataset). Then run:

```powershell
python scripts\evaluate_retrieval.py
```

It reports top-1 and top-3 accuracy and lists the misses. `--no-translate` evaluates TF-IDF alone on English queries.

**Before you quote a number:** record the test-set size and how it was labelled, and note the versions of the keyword list and model. The report prints file hashes for this.

## Deploy to Vercel (free Hobby plan)

1. Build the index locally and commit `data/index/tfidf_index.json`.
2. Push to GitHub and import the repo in Vercel. `vercel.json` sets everything up:
   - the Vite build goes to `web/dist`
   - FastAPI runs at `api/index.py`
   - `/api/*` is routed to FastAPI
   - the function's `maxDuration` is 60 s
3. In the Vercel project, open **Settings → Environment Variables** and add `SUNBIRD_API_KEY`.
4. Deploy, then open `https://<your-app>.vercel.app/api/health`. It should return `{"status":"ok"}`.

Notes:
- **Runtime size:** the function installs only `requirements.txt` (fastapi, requests, pyyaml, python-dotenv). pandas and scikit-learn are for local work only.
- **Time budget:** the whole pipeline is capped at 50 s (`limits.request_budget_seconds`) so it finishes inside the 60 s function limit.
- **Quota:** anyone with the URL can use up your Sunbird quota. Messages are capped at 1,000 characters and history at 8 messages, but there is no per-user rate limit. If abuse becomes a problem, add Vercel's firewall rate limiting or a KV-backed limiter.
- **Free-plan terms:** Vercel's Hobby plan is for non-commercial use.

## Privacy

- **Chats:** the server logs no user messages or replies by default. It only logs events such as `crisis=True source=keyword`.
- **Debug logging:** for debugging you can log message text by setting `privacy.debug_logging: true` in `config/settings.yaml`, or `WUMMULA_DEBUG_LOGGING=true`. It logs to the console (stderr); on Vercel, that output appears in the function logs. **Keep it off in production.**
- **Journal:** entries (date, mood, note) are stored only in the browser's localStorage and are never sent to the server. "Delete all my data" on the journal page erases them.
- **Sunbird:** each message is sent to Sunbird AI to generate the reply, so their data policy applies.

## Configuration you must check

| What | Where | Status |
|---|---|---|
| Sunbird endpoint, model, rate limits | `config/settings.yaml` → `sunbird` | Taken from the docs via search (`POST https://api.sunbird.ai/tasks/chat/completions`, model `sunflower-14b`). **Verify it.** |
| Support contacts | `config/support_resources.yaml` | **All PLACEHOLDERS.** Fill in verified Ugandan numbers and set `verified: true`. Unverified numbers are shown with a warning and can't be tapped to call. |
| Luganda texts | `config/messages.yaml`, `web/src/i18n.ts`, `web/src/screens/About.tsx` | Drafts. **Native-speaker review needed.** |
| Crisis keywords | `data/crisis_keywords.txt`, `data/unsafe_output_patterns.txt` | Small starter lists. **Must be expanded by native speakers.** |
| Retrieval threshold | `retrieval.min_similarity` (0.15) | Tune it on your retrieval test set. |

## Limitations & safety

- **Not a professional, not an emergency service.** Wummula cannot assess risk the way a trained person can, and it cannot call anyone or send help. If someone is in danger, they need a person.
- **Crisis detection will miss things.**
  - The keyword list is small and not written by native speakers.
  - The classifier is a general language model, not a validated clinical tool. Indirect language, metaphor, sarcasm and slang can all get past both layers.
  - When the classifier fails, the system treats the message as possible crisis, which causes false alarms rather than misses. It can't help if the model *confidently* answers "low" for a message that is really high risk.
- **Only the current message and the previous one are checked for crisis.** Risk that builds up slowly over a long conversation may not be caught.
- **The output check only matches listed patterns.** Unsafe advice phrased in other words can get through. The system prompt forbids such content, but language models don't always follow instructions.
- **The knowledge base is from the US and in English.** Answers are translated by the model, so cultural fit and nuance can be lost, and some advice may not suit a Ugandan context.
- **Retrieval is lexical (TF-IDF).** Paraphrases with no shared words are missed. Translation errors carry over into retrieval.
- **No real evaluation has been run yet.** The metrics mean nothing until the real, native-speaker-built test sets exist.
- **Luganda quality depends on Sunflower-14B.** No professional reviews replies before users see them.
