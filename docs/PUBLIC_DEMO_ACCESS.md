# Public demonstration access policy

The [live demo](https://webintentos-klb6.onrender.com) exposes only generated synthetic business data. With explicit project-owner authorization, the main [README](../README.md#live-demo--demo-accounts) publishes a dedicated Analyst credential. It was randomly generated for this cloud demo, verified against the live Render environment and checked against every local owner-account password hash: it does not authenticate any local owner account. The three cloud account passwords are distinct. No external-service password reuse was introduced by deployment tooling; credentials for unrelated services are not inspected.

## Public and private roles

- **Public Analyst:** reads business summaries, orders, payments, products and inventory; creates comparison/stock/report workflows and report artifacts. It cannot read customer/ticket details, assign tickets, simulate refunds, manage accounts or change application configuration. “Read-only” refers to business records: sessions, workflows, report artifacts and audit evidence still create database records.
- **Private Operations Manager:** can change ticket assignment and perform exactly confirmed synthetic refunds. Public sharing could consume refundable balances, change records and interfere with judges, so its credential remains private.
- **Private Support Agent:** scoped to assigned tickets and related synthetic context. Its credential remains private to preserve the separate support walkthrough.
- **Administrator:** disabled on public-demo initialization; no administrator credential is published. No web account-management, password-change, configuration-write or database-reset endpoint is exposed.

Visitors sharing a login share that actor's history, reports and audit views. This is not per-visitor isolation. Do not enter personal/confidential information. Shared account/IP throttling can affect visitors; repeated workflows can consume storage or free quotas. Authorized elevated judge activity can alter the shared synthetic fixture. Financial operations remain simulations only, bounded by integer minor units, available refundable balance, version checks, exact approval, authorization, transactions and idempotency. No real financial integration exists.

## Verification and remaining limits

The access review checks the actual Free service's repository/workspace, synthetic profile, isolated SQLite path, simulation-only setting and dedicated credential environment values without printing them. Live validation checks role login, dashboard, logout/session revocation, Analyst denial of refund/assignment and customer/ticket access, absent privileged endpoints, unavailable administrator login using the public credential, and a six-attempt throttle probe on a unique nonexistent account. Genuine browser checks execute the three README examples and verify rendered results. These actions create demonstration workflow/authentication evidence, not mutations to business records.

The deployed bootstrap disables administrator accounts; the configured public credential does not authenticate as administrator. The app's existing process-local login throttle limits attempts per account/IP within one minute. It is not distributed abuse protection and is unchanged. There is no guarantee against quota exhaustion or disruption by shared visitors. Free storage, sessions, history, reports, audits and idempotency can disappear after filesystem loss; recovery creates a fresh approved synthetic fixture. See [Free hosting limitations](RENDER_FREE_DEMO.md).

[Sanitized live verification](evidence/public-demo-access.json) records the observed role/logins, denials, throttle statuses, browser-verified commands and preservation checks without credentials or session tokens. The scanner exception can be checked with `backend/.venv/Scripts/python.exe deploy/verify_public_credential_policy.py`; run the standard secret scan as usual and the repository audit with `--output .tmp/public-demo-repository-audit.json` to preserve historical evidence files.

## Narrow secret-scanning exception

[public-demo-credential-policy.json](../deploy/public-demo-credential-policy.json) identifies one account, one repository path, one table-cell format and the SHA-256 of the intentionally public Analyst password. The repository auditor masks only that exact cell when checking known configured credential values. The password remains forbidden everywhere else. Other judge passwords, local/recording/server secrets and infrastructure token patterns remain scanned; token-pattern scanning also checks the original unmasked README.

This is a documented public-demo exception, not a global secret-scan exclusion. The ordinary secret scanner remains enabled and unchanged. If a public password changes, update the live dedicated credential, README and exact hash together after verification. Never substitute a local password, signing secret, API key or privileged credential.
