# Failure recovery matrix — Task 04

All faults operate only on isolated test fixtures. Production has no fault routes or user-selectable injection controls. Test hooks require APP_ENV=test and an in-process callable supplied by test code. No distributed worker system was introduced.

| Fault | Test / injection | Observed contract | Recoverability / limits |
| --- | --- | --- | --- |
| A: Before commit | test_transaction_faults_roll_back_all_protected_state, four persistence points | Domain, consumed approval, idempotency and success audit all roll back; HTTP 500 on unavailable persistence | Retry only after storage recovery and authoritative state lookup; no false recorded success |
| B: After commit, before response | test_commit_interruption_is_reconciled; test_hard_restart_after_refund_commit_and_missing_ui_ack | Existing ticket/refund effect and idempotency discovered; no repeated mutation; fresh verification and pending UI | OSError reconciles in bounded execution retry; simulated process interruption requires explicit authorized resume |
| C: Transient read | test_recovery_and_verification_disagreement; reliability.spec export | Actual failed attempt retained, retry succeeds, fresh state verified | At most two retries, 100/300ms delays |
| D: Permanent business failure | original permanent export test; wrong-result tests | Explicit failed/partial result, no retry until success loop | No automatic compensation or hidden reversal |
| E: Stale state | test_replan_invalidates_sensitive_approval; concurrent assignment/refund tests | Version mismatch, trusted re-resolution, new plan revision; old approval invalidated | At most two replans; explicit execute and fresh exact approval required |
| F: Permission change | test_permission_revoked_after_approval_and_direct_gateway; test_permission_revoked_after_commit_preserves_partial_status | Before write: denied/no mutation. After durable write: partial state retained, later forbidden action stops | History/artifact data rechecked; role downgrade may redact execution detail while persisted partial status remains |
| G: Missing browser acknowledgment | reliability.spec missing presentation/reload; PresentationSafety.test | Business remains verified; UI stays pending; no fake succeeded indicator | History reopen and Open result view recover presentation without repeating the write |
| H: Application restart | hard restart test creates a new app/engine after lost response | Durable step/artifact/idempotency reconciled; one ledger effect | No automatic startup replay or process lease; explicit authenticated resume only |
| I: Verification disagreement | wrong-read/write result tests; test_fresh_connection_disagreement_preserves_committed_write | Incorrect precommit result rolls back; postcommit mismatch marks partial with fresh_read_verified=false | Committed effect retained; terminal partial is not blindly rerun |
| J: Audit/database outage | four persistence fault tests; test_atomic_audit_failure | Protected write cannot commit without its audit/idempotency/approval state; generic error without stack trace | Cannot promise durable failure evidence when the audit database itself is unavailable |

SQLite uses BEGIN IMMEDIATE for write decisions and serialized execution metadata transitions; foreign keys and a 10-second busy timeout are enabled. Separate sessions/connections and a thread barrier exercise simultaneous requests. Write serialization is intentional. This is single-process SQLite evidence, not proof of distributed or external exactly-once behavior.

The assignment concurrency test completes both read prerequisites before releasing the write barrier. Without that synchronization, a legitimate concurrent change may be detected during independent read verification instead; such a safe stop is not a lost-write failure. Competing refunds preserve cumulative balance and require renewed approval after stale-state replanning.

Application audit routes are read-only; ORM update/delete listeners reject modification. Recognized development/test fixture reset uses explicitly guarded bulk deletion. Privileged direct SQL and filesystem access remain outside append-only enforcement. Records are not cryptographically tamper-proof.

Actual sanitized before/after states and JUnit test outcomes are indexed in docs/evidence/task04-integrity.json. Final command/result details are in TASK_04_COMPLETION_REPORT.md.
