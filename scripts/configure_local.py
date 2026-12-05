"""Generate local-only configuration without printing secrets or overwriting .env."""
from pathlib import Path
import secrets

root = Path(__file__).resolve().parents[1]
env = root / '.env'
if env.exists():
    print('Existing .env preserved.')
else:
    env.write_text('SESSION_SECRET=' + secrets.token_urlsafe(48) + '\n'
                   'APP_ENV=development\nCOOKIE_SECURE=false\n'
                   f'DATABASE_URL=sqlite:///{(root / "data/webintentos.db").as_posix()}\n'
                   'FRONTEND_ORIGIN=http://localhost:5173\n'
                   'VITE_API_BASE_URL=http://localhost:8000/api/v1\n'
                   'SIMULATED_PAYMENTS_ONLY=true\n', encoding='utf-8')
    print('Created ignored .env with a new random secret. No credentials displayed.')
