# Installed direct dependency inventory

Observed from local metadata, updated for the Task 04 security fixes. Transitive versions are pinned in the lockfiles. License metadata is not a completed legal review; preserve upstream notices when distributing.

| Package | Exact version | Declared license |
| --- | --- | --- |
| fastapi | 0.136.3 | MIT |
| pydantic | 2.12.5 | MIT |
| pydantic-settings | 2.14.2 | MIT |
| SQLAlchemy | 2.0.44 | MIT |
| uvicorn | 0.40.0 | BSD-3-Clause |
| argon2-cffi | 25.1.0 | MIT |
| alembic | 1.17.2 | MIT |
| httpx | 0.28.1 | BSD-3-Clause |
| pytest | 9.2.0 | MIT |
| react | 19.3.1 | MIT |
| react-dom | 19.3.1 | MIT |
| lucide-react | 0.468.0 | ISC |
| @types/react | 19.3.3 | MIT |
| @types/react-dom | 19.3.0 | MIT |
| typescript | 5.9.3 | Apache-2.0 |
| vite | 7.3.8 | MIT |
| vitest | 4.1.12 | MIT |
| @testing-library/react | 16.3.3 | MIT |
| @testing-library/jest-dom | 6.9.1 | MIT |
| jsdom | 27.4.0 | MIT |
| @playwright/test | 1.65.2 | Apache-2.0 |

Task 04 also pins transitive Starlette 1.3.1 (BSD-3-Clause) to resolve advisory findings. No other application packages changed. npm audit 11.13.0 reported zero advisories; pip-audit 2.10.1 checked all 33 pinned Python packages and reported zero known findings after the update. The audit tool was installed only in ignored .tmp/audit-venv, outside the application environment. See SECURITY_VALIDATION.md for findings, sources and limits.
