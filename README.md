# HR/IT Helpdesk Agent
LangGraph agent with RAG (with sources), an MCP server over PostgreSQL, guardrails and voice.

```
voice -> Whisper -+
text -------------+-> input guard -> router -> policies (Chroma) / MCP -> Postgres
                                            -> answer -> PII redaction -> text / Piper
```

## Setup
Needs Python 3.12, Docker Desktop, Git, and free keys from Google AI Studio and Groq.

Windows (PowerShell):
```
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
copy .env.example .env
```
macOS / Linux:
```
python3.12 -m venv .venv
source .venv/bin/activate
cp .env.example .env
```
Put your two keys in `.env`, then, from the project folder:
```
python scripts/setup_env.py
pip install -r requirements.txt
python -m piper_tts.download_voices en_US-lessac-medium --data-dir voices
docker compose up -d db
python -m pytest tests/test_offline.py
python -m tests.evaluate
streamlit run app/ui.py
```
Open http://localhost:8501. The first question downloads the embedding model.

Everything in Docker instead: `docker compose up --build`
Reset the database after editing `db/init.sql`: `docker compose down -v`

## Security design
- Identity is set by the application. No MCP tool accepts an employee ID, so the model cannot request another person's records.
- Fixed, parameterised SQL and a least-privilege database role. The model writes no SQL.
- Retrieved documents are treated as data; instruction-like lines are removed (`policies/vendor_note.md` is a planted attack).
- Ticket creation needs user confirmation.
- Voice is transcribed and then goes through the same graph.

## Test results
Run `python -m tests.evaluate` and paste `eval_results.md` here.

## Limitations
Demo login instead of real authentication. Regex guardrails can be bypassed by rephrasing; authorization does not rely on them. No conversation memory. Synthetic data only.

## Extending
- New database feature: add one `@mcp.tool()` in `app/mcp_server.py` (grant table rights in `db/init.sql`).
- New policy: add a `.md` file with `##` sections to `policies/`.
- Next ideas, in order: apply-for-leave with confirmation; LLM injection classifier (Llama Prompt Guard); conversation memory; real login; monday.com tickets.

## Tests and CI
`python -m pytest` runs the unit and agent tests. The database tests also run when `TEST_DATABASE_URL` is set.
GitHub Actions (`.github/workflows/ci.yml`) runs all of them against a fresh Postgres on every push.
See `AUDIT.md` for known security gaps and when each gets fixed.
