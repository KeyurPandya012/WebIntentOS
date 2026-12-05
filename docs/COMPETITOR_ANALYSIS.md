# Research and competitor analysis

Reviewed 5 December 2026. Facts below come from official vendor documentation; proposals are WebIntentOS design choices, and assumptions require later testing. This is a focused capability review, not an exhaustive market survey or evidence of global novelty. No competitor product was installed or benchmarked.

| Area | Verified documentation facts | Proposed response / inference |
| --- | --- | --- |
| Microsoft Copilot Studio | Tools support dynamically chosen orchestration, confirmation settings and configurable authentication context. [Official tool documentation](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-tools-custom-agent) | Tool execution and confirmations already exist elsewhere. Differentiate through inspectable finite-state cost optimization and a small reproducible offline demo, not a claim to invent tool use. |
| Salesforce Agentforce | Trust documentation describes permission-dependent action access and guardrails. [Trust and Agentforce](https://help.salesforce.com/s/articleView?id=sf.copilot_trust.htm&language=en_US&type=5); [official agentic patterns](https://architect.salesforce.com/docs/architect/fundamentals/guide/agentic-patterns.html) describes topics/actions and configurable runtime constraints. | A typed registry and scoped permission enforcement are baseline responsibilities. Show step evidence and approval binding within one app. No claim that Salesforce lacks these capabilities. |
| Conventional enterprise analytics | Power BI reports expose filters, slicers and drilling; dashboards and reports have different interaction models. [Report exploration](https://learn.microsoft.com/en-us/power-bi/explore-reports/explore-reports-overview), [dashboard overview](https://learn.microsoft.com/en-us/power-bi/consumer/end-user-dashboards) | Use WebIntentOS's own manual UI as the benchmark control. Business analytics products can include natural-language features; calling all dashboards static or incapable of intent handling would be inaccurate. |
| Intent-driven navigation | SAP documents semantic-object/action intents and target mapping. [Intent-based navigation](https://help.sap.com/docs/ABAP_PLATFORM_BW4HANA/a7b390faab1140c087b8926571e942b7/745586a3468640d48b84ffe0e28fe473.html) | Intent routing predates this project. Proposed extension for this demo is multi-step state transitions with verified domain effects. |
| Agent web automation | Playwright documents a browser-control CLI designed for coding agents. [Coding agents](https://playwright.dev/docs/getting-started-cli) | Browser control is a different execution surface. WebIntentOS will dispatch registered domain actions directly; Playwright is for end-to-end verification, not a runtime permission mechanism. |

## Practical differentiation, proposed

1. Show why a particular route was chosen: current state, eligible transitions, cost and skipped redundant actions. Show alternate costs without claiming universal optimality.
2. Pair every write with database evidence and a visible UI projection; distinguish committed business state from a disconnected browser.
3. Demonstrate one denied action, one ambiguous entity and one failure with bounded recovery as first-class experiences.
4. Publish repeatable fixture identifiers, benchmark cases and raw logs. A simulation ledger makes refunds inspectable without external money movement.
5. Keep both interaction modes complete enough for a within-application comparison.

All five are implementation proposals, not current capabilities. The combination and explainability are the originality opportunity; natural-language automation, RBAC and auditing are established patterns.

## Access limitations and research quality

All four hackathon pages were readable; see [compliance sources](HACKATHON_COMPLIANCE.md). Microsoft and Playwright body text was accessible. Salesforce Help returned content with a CSS/loading wrapper; relevant security material was also present in its official search extract, and the separate Architects result supplied architectural context. SAP's direct page returned no readable body; only its official indexed extract was available. SAP conclusions are deliberately limited to that extract. Search snippets do not establish complete feature inventories or product limitations. Vendor documentation can change; recheck significant claims before submission. No paid access, account login, competitor source copying or unofficial research sources were used.
