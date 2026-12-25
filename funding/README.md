# Nodalia Development Fund

**Free software. Built for everyone. Funded together.**

Nodalia builds open-source desktop applications and tools for students, professionals, researchers, creators and teams. The fund supports the work of maintaining that ecosystem as an independent project. It is the project's name for its financing programme.

## What sponsorship supports

- Development, long-term maintenance, contributor time and specialist work.
- Build infrastructure, installer distribution, servers and computing resources.
- Security, audits, accessibility, translation and documentation.
- Scientific validation, interoperability and testing against real files and workflows.

The [product status page](https://getnodalia.com/estado/) records availability and maturity. Commitments about validation, compatibility or delivery require evidence from the project concerned.

## Access and technical independence

All Nodalia applications and features are free of charge. Their source stays open, and each repository's licence governs personal, educational and commercial use. Sponsorship is voluntary. Everyone receives the same software, updates and access, with no paid version, usage quotas, advertising injected into the apps or sale of user data. Apps that work offline keep doing so.

A contribution buys no roadmap vote, early access, support agreement, consulting or custom development. Technical decisions follow the project's engineering and review processes. Any future paid services are agreed and accounted for independently.

## Recognition and reporting

Thank one-time and monthly sponsors on the same opt-in basis. Get explicit permission for each public name, link or logo and honour requests to withdraw it. Keep private sponsorship private. Acknowledgements such as founding supporter describe a contribution to the fund and carry no governance rights.

Use [the reporting template](reports/) for aggregate results and [the Sponsors setup](github-sponsors.md) to review the proposed amounts and prepare GitHub. Direct questions and recognition requests to [hola@getnodalia.com](mailto:hola@getnodalia.com).

## Application integration

Use `https://getnodalia.com/sponsor/` as the provider-independent URL. Prefer an existing, localised **Support Nodalia** action in About or community settings. NDL egui apps can reuse `nodalia_theme::about::Link`, as the Launcher does. Add the link to the app's existing `Info::links` and pass the label through its translation catalogue.

```rust
Link {
    label: support_label,
    url: "https://getnodalia.com/sponsor/",
}
```

Keep the existing source link in the same section. Open the system browser only on explicit activation. The action needs no payment SDK, account checks, subscription state, background request or analytics.
