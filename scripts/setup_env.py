"""Create or update .env with random database passwords. Existing API keys are kept."""
import secrets
from pathlib import Path

root = Path(__file__).resolve().parent.parent
env = root / ".env"
source = env if env.exists() else root / ".env.example"
values = dict(l.split("=", 1) for l in source.read_text(encoding="utf-8").splitlines()
              if "=" in l and not l.startswith("#"))
for key in ("POSTGRES_PASSWORD", "APP_DB_PASSWORD"):
    values[key] = values.get(key) or secrets.token_hex(16)
url = values.get("DATABASE_URL", "")
if not url or "helpdesk_app:helpdesk_app@" in url:
    values["DATABASE_URL"] = f"postgresql://helpdesk_app:{values['APP_DB_PASSWORD']}@localhost:5433/helpdesk"
env.write_text("".join(f"{k}={v}\n" for k, v in values.items()), encoding="utf-8")
print(".env is ready")
