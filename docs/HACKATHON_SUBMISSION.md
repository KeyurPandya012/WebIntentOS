# Hackathon submission copy and owner checklist

Prepared locally for owner review. No form was filled or submitted. Official pages reviewed 5 December 2026, Asia/Kolkata: [submission form](https://snh.hiringspectov.com/submission/), [presentation format](https://snh.hiringspectov.com/submission/format/), [rules](https://snh.hiringspectov.com/rules/). The published deadline is **6 December 2026**. No precise deadline hour/timezone was verified; check the owner's official communications rather than invent a cutoff.

## Mandatory form fields and links

| Field observed on official form | Value / owner action |
| --- | --- |
| Registration ID | **[OWNER VERIFIED REGISTRATION ID]** from private confirmation; never copy the form's sample |
| Project ID | **[OWNER ASSIGNED PROJECT ID]**; do not assume this is SNH-WD-05 |
| Full Name | **[OWNER FULL NAME]** |
| Email ID | **[OWNER REGISTRATION EMAIL]** |
| Mobile Number | **[OWNER 10-DIGIT INDIAN MOBILE]** |
| Problem Statement | Paste reviewed text below |
| Proposed Solution | Paste reviewed text below |
| Technologies Used | Paste concise stack below |
| PPT (Drive Link) | **[OWNER VIEWABLE DRIVE PRESENTATION/PDF LINK]**, accessible to anyone with the link |
| GitHub / Source Code Repository Link | **[OWNER AUTHORIZED ACCESSIBLE REPOSITORY LINK]** |
| Demo Video | **[OWNER ACTUAL VIDEO LINK]**, maximum five minutes |

The current form does not show separate title, impact, innovation, evaluation or disclosure inputs. Their copy below belongs in the presentation/README or a supported additional field if the live form changes. All eleven fields above are marked required. The rules describe additional possible materials and require original work, significant third-party/AI disclosure and working evaluator-accessible links. Individual participation applies; no second participant or invented team identity should be added.

## Project identity

**Title:** WebIntentOS  
**Tagline:** From User Intent to Verified Action  
**Track:** Web Development  
**Mapped challenge:** SNH-WD-05  
**Assigned submission Project ID:** owner to verify independently.

## Problem statement

Enterprise operations users often navigate several screens, search for records and remember action sequences to investigate a failed payment, compare products or assign support work. A shortcut must preserve current permissions, resource scope and approval requirements while showing whether the intended business result actually occurred. WebIntentOS addresses this problem for a synthetic operations workspace with bounded, supported objectives.

## Proposed solution

WebIntentOS combines a conventional React operations workspace with a written-objective interface. A deterministic offline interpreter produces typed goals and scoped entity resolution. A state-space Dijkstra planner selects a minimum modeled-cost sequence within configured limits. Users inspect the plan before registered actions execute through a shared authorization gateway. Protected writes recheck approval, permissions and versions, use persistent idempotency, and commit business results with execution evidence. Fresh database verification establishes the business outcome, while the browser separately acknowledges the matching rendered result. The working application includes payment investigation, product comparison, low-stock views, ticket assignment, monthly net receipts/CSV and explicitly confirmed synthetic refund simulation.

## Innovation and differentiation

The implementation connects current application context to bounded planning and makes execution evidence visible in Workflow Intelligence Studio. It distinguishes modeled plan cost, measured UI interactions, business verification and presentation acknowledgment. Manual and objective-driven controls share the same policy and dispatch boundary. Persisted approvals, idempotency and result evidence support safe recovery after selected failures. This is a deterministic web application, with no runtime trained language model or arbitrary browser automation.

## Technologies used

React 19, TypeScript, Vite, Lucide, Python 3.13, FastAPI, Pydantic, SQLAlchemy, Alembic, SQLite, Uvicorn and Argon2. Verification: pytest, Vitest, Testing Library and Playwright with Microsoft Edge. Evaluation charts: Matplotlib/NumPy in a separate existing tooling environment. Exact versions and upstream notices accompany the repository. No runtime LLM provider or financial service is integrated.

## Business applicability and expected impact

The prototype applies to bounded internal commerce operations, support desks and reporting where users benefit from an inspectable sequence and explicit result evidence. It may reduce navigation for some tasks. The measured study found mixed interaction savings; it provides no human-time, revenue, adoption or production ROI estimate. All business data is synthetic, and no real customers, enterprise deployment or financial transfers are claimed.

## Actual evaluation results (retain in presentation and README)

| Measure | Observed result |
| --- | --- |
| Intent recognition | 21/30, **70%** |
| Parameter exact match | 25/30, **83.33%** |
| Scripted UI goals | **54/54** |
| Manual / intent interactions | **111 / 96** |
| Aggregate / median paired reduction | **13.51% / 0%** |
| Returned optimal paths | **60/60**, among **129 total bounded cases** |
| Defined forbidden requests blocked | **17/17** |
| Correlated rejection audits | **3/17**, incomplete |
| Recoverable faults recovered | **5/5** |
| Integrity agreement | **21/21**, zero false successes |
| Regression baseline and final release | **231 passed**, production build passed |

The 90% recognition, 85% extraction and 30% median interaction-reduction proposals were missed. Corpus labels were frozen before execution, but the same development agent authored the post-development corpus after implementation. The UI comparison used nine eligible scenarios, three repetitions/mode, 27 pairs and zero humans. Bounded planner outcomes include unreachable and budget-exhaustion cases; 60/60 applies only to returned plans. Task 05 API sequence p95 was 365.59–889.00 ms with n=30 for each of eight workflows, excluding auth/setup/human/UI. Local HTTP read load used 240 requests and zero failures; 20-client p95 was 412.66 ms. See [full evaluation](BENCHMARK_RESULTS.md) and raw artifacts for scope and denominators.

## Limitations and future scope

Limited grammar coverage, partial rejection auditing, single-node SQLite, process-local throttling, synchronous sequential execution, cooperative deadlines, bounded lists, actor-owned history and incomplete accessibility certification remain. Same-origin static production configuration is locally tested; public hosting/TLS/proxy and enterprise scale are unvalidated. Future work prioritizes independent language evaluation, complete rejection auditing, human usability/accessibility review and validated production operations. [Complete limitations](KNOWN_LIMITATIONS.md).

## AI and third-party disclosure

Codex assisted with source implementation, tests, synthetic evaluation corpus, independent oracles, result aggregation, charts and release writing. The owner remains responsible for understanding and verifying the implementation. The application runtime uses a deterministic grammar and no trained model/provider. Synthetic records come from the repository's generator. Genuine app screenshots and measured chart data support the results. No AI-generated product screenshots, fabricated human participants, paid service, real payment system or downloaded model were used. Significant frameworks and license notices are in [third-party disclosure](THIRD_PARTY_NOTICES.md) and [AI-use history](AI_USE_DISCLOSURE.md).

## Remaining manual submission steps

1. Verify registration eligibility, selected track, private identifiers and assigned Project ID from official owner records.
2. Assemble/export the deck using `PRESENTATION_CONTENT.md`, fill owner identity fields and review every slide.
3. Record the actual ≤5-minute video using the isolated runbook; inspect it for credentials, truthful state transitions and readable results.
4. With explicit owner authorization, publish the reviewed source repository, upload the presentation/PDF and video, and supply real links above. A public live deployment is not a required field on the reviewed form.
5. Open all three links signed out, check evaluator access, verify no private configuration/data, then manually submit before the verified deadline. Retain confirmation and an offline backup. Do not treat a prepared local package as a completed submission.
