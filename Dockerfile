# Same-origin deployment candidate. Build/run only after owner service approval.
FROM node:24-bookworm-slim AS frontend-build
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim-bookworm AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    APP_ENV=production COOKIE_SECURE=true SERVE_FRONTEND=true \
    SIMULATED_PAYMENTS_ONLY=true DEPLOYMENT_PROFILE=free-demo \
    PUBLIC_DEMO_DEPLOYMENT=true PUBLIC_DATA_DIR=/tmp/webintentos-demo \
    DATABASE_URL=sqlite:////tmp/webintentos-demo/webintentos.db PORT=10000
WORKDIR /app
COPY backend/requirements.lock.txt /app/backend/requirements.lock.txt
RUN python -m pip install --no-cache-dir -r backend/requirements.lock.txt \
    && groupadd --gid 10001 webintent \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin webintent \
    && mkdir -p /var/data /tmp/webintentos-demo && chown 10001:10001 /var/data /tmp/webintentos-demo
COPY backend/app /app/backend/app
COPY backend/migrations /app/backend/migrations
COPY backend/alembic.ini /app/backend/alembic.ini
COPY deploy/bootstrap.py /app/deploy/bootstrap.py
COPY submission/THIRD_PARTY_NOTICES.txt /app/THIRD_PARTY_NOTICES.txt
COPY --from=frontend-build /build/frontend/dist /app/frontend/dist
EXPOSE 10000
# Bootstrap drops to UID/GID 10001 before touching the DB or running the API.
# Only the /var/data mount directory ownership is initialized, never recursively.
ENTRYPOINT ["python", "/app/deploy/bootstrap.py"]
