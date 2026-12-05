# Known limits and release boundaries

These limits accompany all submission claims. The accepted evaluation remains unchanged at Task 05 checkpoint 1437068, application revision 57364f1.

| Area | Actual limitation / evidence |
| --- | --- |
| Language | Bounded deterministic grammar, 21/30 post-development goal recognition (70%), parameters 25/30 (83.33%); proposed 90%/85% targets missed |
| Corpus | Same development agent authored it after implementation and froze labels before execution; no independent pre-development held-out evaluation |
| Efficiency | 54 scripted UI goals, 27 pairs, 111/96 units; 13.51% aggregate and 0% median reduction, missing 30% median proposal; some flows require more intent interactions |
| Human evidence | Zero participants; no human completion-time, ROI or general usability conclusion |
| Planner | 60/60 returned valid optimal paths, among 129 bounded cases; 15 budget outcomes retained; finite grounded model only |
| Rejection auditing | Defined forbidden cases 17/17 blocked, but only 3/17 have required correlated actor/reason rejection audit |
| Recovery | 5/5 recoverable cases; permanent safe stops and pending UI acknowledgment are separate, no distributed lease/worker recovery claim |
| Verification | TP9/TN12/FP0/FN0 on 21 controlled integrity cases, not a proof against every possible defect |
| Persistence / concurrency | Single SQLite DB, serialized writes, single-node synchronous sequential execution, no validated distributed deployment |
| Deadlines / throttling | Cooperative handler deadlines and process-local login throttle, no hard interruptible workers or distributed rate limit |
| API / browser timing | 30 in-process samples/eight workflows; API sequence p95 365.59–889.00 ms. Browser groups have three repeats/mode and cannot support reliable tail latency or human-speed claims |
| Load | 240 local HTTP reads, no failures; 20-client p95 412.66 ms exceeds 300 ms proposal. Controlled concurrent writes are separate ASGI/session observations, not TCP write-capacity measurements |
| Scope | Actor-owned workflow/history/audit, 100-row read caps, bounded monthly reports; no organization-wide audit console |
| Money | INR minor-unit simulation only; no provider, settlement or real refund |
| Accessibility | Keyboard/mobile/regression checks exist; complete WCAG certification and assistive-technology review remain unverified |
| Production | Same-origin static/config/cookie/header behavior tested locally; public TLS/proxy, backups/restore operations, monitoring and enterprise capacity not validated |
| Dependencies | Exact lock versions, Python pins lack package hashes; zero known advisories at Task 05 scan is time-limited, not a future security guarantee |
| Submission | Owner identity/assigned Project ID, accessible source/Drive/video links, deck export, real recording and manual submission remain owner work |

No new application release blocker was observed in final regression. Public hosting and final submission are **pending explicit owner actions**, not completed deliverables. Original project licensing is not automatically assigned. Review third-party notices when distributing. Future work should address measured language and auditing gaps before adding broad feature claims.
