# Security audit

| Finding | Status |
|---|---|
| Database passwords committed in SQL and Compose | Fixed (step 0) |
| MCP subprocess inherited API keys | Fixed (step 0) |
| Injection filter blocked normal questions | Improved (step 0); regex stays a tripwire only |
| Container ran as root; app container received the whole .env | Fixed (step 0) |
| Demo login; no real identity | Open, step 1 |
| Database role can read all employees' rows | Open, step 1 (row-level security) |
| Personal data in questions reaches the LLM | Open, step 2 |
| Tool names and arguments not validated against an allowlist | Open, step 2 |
| Exception logs may contain user text | Open, step 2 |
| No rate limits | Open, step 2 |

Signed identity tokens: with a local stdio server, the app that launches it already holds the database
credentials, so a token adds little. Add verified tokens if the MCP server becomes a separate service.
