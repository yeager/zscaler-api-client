# ZS API Client

<img src="assets/branding/zs-api-client-logo.png" alt="ZS API Client" width="128" align="right">

🔐 A Postman-like desktop application for published Zscaler APIs

[![Latest Release](https://img.shields.io/github/v/release/yeager/zscaler-api-client)](https://github.com/yeager/zscaler-api-client/releases)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL%203.0-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey)](https://github.com/yeager/zscaler-api-client/releases)

![Screenshot](screenshots/main.png)

Current release: [v2.10.0](https://github.com/yeager/zscaler-api-client/releases/tag/v2.10.0).

## 🛡️ Security First

ZS API Client is built with security as a top priority:

### Credential Security
- **System Keychain Integration** – All credentials stored securely in macOS Keychain, Windows Credential Locker, or Linux Secret Service
- **No Plain Text Storage** – Sensitive data never written to disk in readable format
- **Memory Protection** – Credentials cleared from memory when not in use

### Update Security
- **Verified Updates** – Update checker verifies releases from trusted GitHub repository only
- **Author Verification** – Accepts releases from maintainer `yeager` or the repository's GitHub Actions publisher, always from the trusted repository
- **SSL Enforcement** – All update checks use HTTPS with certificate verification
- **Pre-release Warnings** – Clearly indicates when a release is a pre-release version

### API Security
- **Per-Session Tokens** – Each API type maintains its own authentication token
- **Product-correct legacy authentication** – Supports ZIA `JSESSIONID`, ZPA bearer tokens, ZDX v1/v2 bearer tokens, and Client Connector `auth-token` JWT sessions
- **Automatic Session Cleanup** – Sessions terminated when app closes
- **No Telemetry** – Zero tracking, analytics, or external connections except Zscaler APIs
- **OAuth 2.0 Support** – Modern authentication for all newer APIs

## ✨ Features

### API Coverage
- **Automation Hub catalog** – 1,700+ executable REST operations generated from
  [Zscaler Automation Hub](https://automate.zscaler.com), including:
  - AI Security, Business Insights, EASM, Event Monitoring, and URBAC
  - ZIA (Zscaler Internet Access)
  - ZPA (Zscaler Private Access)
  - ZDX (Zscaler Digital Experience)
  - ZCC (Client Connector)
  - ZIdentity (Identity & Access Management)
  - Zscaler Cellular and Cloud/Branch Connector
  - AI Guard and Risk360 analytics
- **Reproducible updates** – `python3 scripts/update_api_catalog.py` refreshes
  the bundled REST and ZInsights GraphQL catalogs from the official published OpenAPI operations and GraphQL documentation. The full
  request/response contracts are bundled for offline inspection in **API Guide → View full API contract**.
  Search-index announcement text is never used as an API contract.
- **ZInsights GraphQL** – Browse all 128 documented analytics queries and 244 schema
  types, load official query examples for review, or introspect an authenticated endpoint.

### Developer Experience
- **1,700+ Endpoints** – Browse all executable Automation Hub REST operations in an organized tree view
- **Inline Documentation** – Direct links to official Zscaler API docs for each endpoint
- **API Guide contracts** – Inspect documented query, path, and header fields with types, required flags, defaults, body templates, and response codes directly in the request editor
- **Complete collection reads** – Explicitly follow documented numbered, offset, or cursor pagination with hard page/transfer limits, retained page envelopes, and partial-result warnings
- **Rate-limit-aware reads** – Safely retry only idempotent GET, HEAD, and OPTIONS requests with cancellable, bounded `Retry-After`/exponential backoff; write requests are never retried automatically
- **Documentation-grounded AI** – Natural-language matches attach the same request contract and suggest only parameters published for that operation
- **50 everyday presets** – Prepare common user, group, location, application, device, and alert operations. Search presets, load a task, fill required values, and add documented or custom query/header/JSON fields without sending automatically.
- **Request Builder** – Full control over URL, params, headers, and JSON body
- **Dataflow chains** – Build reviewed, same-host workflows where later requests safely reference earlier JSON values; inspect a status chart/table and export masked evidence
- **Complete HTTP bodies** – Send JSON, raw text, URL-encoded forms, or multipart file uploads without persisting local file paths
- **Binary downloads** – Preserve CSV, ZIP, PDF, certificates, and other files byte-for-byte with safe filenames, explicit export confirmation, and configurable transfer limits
- **Syntax Highlighting** – Beautiful JSON response formatting
- **Copy as cURL** – Export any request for command-line use or scripting
- **Request History** – Browse redacted requests by tenant environment; cross-environment replay is blocked until the matching profile is active
- **Adaptive response views** – Inspect masked JSON as a table, chart, tree, heatmap, topology, or GraphQL schema; use export preview to review masking before writing a file
- **Purpose-built visual design** – Responsive zero-trust, investigation, and executive-report artwork enrich onboarding and operational empty states without replacing accessible data views
- **Complete GraphQL envelopes** – Preserve and display `data`, `errors`, and `extensions`, including partial-success responses
- **Portable response exchanges** – Save a versioned, masked request/response package and reopen it locally for investigation without restoring credentials or sending a request
- **Environment and response drift** – Compare an active masked response with a saved baseline, align inventories by stable record identity, ignore configured volatile fields, visualize impact, and export masked evidence without network access
- **Complete response exports** – Export masked data as JSON, YAML, XML, CSV, XLSX, NDJSON, Markdown, HTML, multi-page PDF, HAR, PNG, or SVG; explicit table exports retain the full source dataset
- **Typed GraphQL variables** – Extract operation variables into a guided editor, validate required values and nested list/scalar types, and insert them into `body.variables` rather than URL parameters

### Productivity
- **Batch Operations** – Import CSV files for bulk create/delete/update operations
- **PAC Workspace** – Start in a guided mode that generates a minimal PAC from safe direct-bypass patterns and gateway failover, or switch to advanced JavaScript/profile controls. It includes reusable `${VARIABLE}` values, complete PAC-function reference, static syntax/performance checks, explainable URL-decision previews, and improvement tips. Prepare (never auto-send) ZIA validation, custom-PAC upload, listing, and version lifecycle actions, or safely patch a retrieved ZCC forwarding profile for Client Connector/Mobile Portal PAC settings.
- **ZCC app-profile viewer** – Select a specific app profile, inspect its exact forwarding-profile associations, and browse every ZIA/ZPA action and trusted-network setting. Compare embedded configuration with ID-matched forwarding inventory without changing policy.
- **PAC mappings** – Correlate ZIA PAC metadata with every supplied ZCC forwarding-profile action by exact hosted URL or inline PAC fingerprint, highlighting confirmed, inline, unconfigured, and unresolved references without exposing PAC content or guessing by name.
- **Data-center-aware PAC guidance** – Ship a searchable, locally indexed Zscaler Cloud Enforcement Node catalog (CIDRs, proxy/VPN hostnames, GRE and extranet virtual IPs). Hover a PAC line for an explanatory balloon; explicit Zscaler endpoints are correlated to their data center and region without sending PAC content externally. Refresh the source index with `python3 scripts/update_zscaler_config_index.py`.
- **Operations Center** – Local policy diffs and simulations, CSV validation, isolated environment profiles, dashboards, report schedules, and a hash-linked audit trail
- **Digital Policy Twin** – Visualize first-match rule order, explain local decisions, detect overlapping actions, conflicts, redundant or fully shadowed rules, estimate change blast radius, and compare tenant-scoped time-travel snapshots without applying configuration
- **Accelerated SOC telemetry** – Render longer live latency series with pyqtgraph downsampling and clipping, with a Qt-native fallback for minimal or offline source installations
- **Digital experience journey** – Turn complete ZDX or OneAPI REST/GraphQL responses into an observed user → device → network → service-edge → application path, explicit data gaps, issue cards, tables, and accelerated trends
- **Explainable Detection Lab** – Test bounded declarative rules and adaptive median/MAD anomaly thresholds against masked local history without code execution, tenant writes, external transfer, or automatic remediation
- **Change safety and response workflows** – Score policy-change risk, require visible pre-change gates, create and verify integrity-protected rollback artifacts, track guided playbooks, and rank documented API operations into review-only read-first plans
- **Secure integration handoffs** – Export masked local events as JSON Lines, CEF, or LEEF; create a non-executable Terraform review archive; and generate a least-privilege, read-only MCP manifest without installing, starting, or contacting anything
- **Exposure, access and investigation notebook** – Analyze complete response trees for explicit exposure and broad privileges, present guarded defensive-deception ideas, and keep masked tenant-isolated analyst notes without deploying controls
- **SOC Investigation Workspace** – Correlate retained activity, request bodies, audit details, and complete REST/GraphQL response trees into a privacy-safe entity graph, explainable signals, and explicitly non-authoritative potential attack paths; export JSON, GraphML, CSV edge lists, or PNG
- **Continuous assurance** – Evaluate explicit local controls with tenant-scoped baselines, NIST CSF 2.0/CISA Zero Trust navigation, deterministic leadership narratives, score trends, and offline-verifiable Ed25519 evidence packages whose private key remains in the system keychain
- **Tenant-safe environments** – Keep product hosts, client identifiers, enabled APIs, workspace state, and system-keychain credentials separate per environment; switching clears all in-memory sessions, requests, and responses
- **Tenant-scoped operations** – Dashboards, posture, anomalies, incidents, audit views, integrations, support bundles, and reports default to the active environment; Advanced mode provides an explicit cross-tenant overview
- **Configurable privacy boundary** – Credentials are always masked; exports, clipboard data, external AI, webhooks, local automation input, support bundles, scheduled reports, and chart images pseudonymize users, addresses, hosts, tenants, object IDs, and policy/resource labels by default
- **Stable local pseudonyms** – A system-keychain-backed HMAC seed keeps correlations useful without storing an original-to-pseudonym map; Settings provides synthetic preview, category controls, an optional on-screen privacy mode, and explicit seed rotation
- **Background reports** – Optionally register user-level Windows Task Scheduler, macOS LaunchAgent, or Linux systemd jobs so redacted reports run while the GUI is closed; no administrator privileges are required
- **Self-contained visual reports** – Export an offline HTML leadership/SOC report with embedded artwork, responsive metric cards, severity styling, findings, evidence, and configured identifier obfuscation
- **Local governance controls** – Administrator, analyst, and read-only roles; the latter blocks mutating API requests before they leave the client
- **Redacted support bundles** – Create diagnostics archives without API credentials or sensitive request values
- **Localization-ready UI** – Automatic system-language detection and a manual language selector covering 20 language profiles; English is the source language, with reviewed Arabic and Swedish catalogs compiled at build time
- **Light/Dark Themes** – Full theme support with system auto-detection
- **Keyboard Shortcuts** – Efficient workflow with customizable shortcuts
- **What's New Dialog** – See changes after each update

### Enterprise Ready
- **Cross-Platform** – Native builds for macOS, Windows, and Linux
- **Verifiable releases** – SHA-256 checksums, SPDX SBOMs, and GitHub build attestations are generated for each release archive
- **Offline Capable** – Works without internet (except for API calls)
- **Simple installation** – Windows installer plus native macOS and Linux packages
- **Open Source** – Full source code available for security audits

### Native iPad foundation

The repository also includes a native SwiftUI iPad client foundation in
[`ios/ZSAPIClient`](ios/ZSAPIClient). It supports secure OneAPI authentication,
Keychain-only client-secret storage, HTTPS-only requests, and an iPad split-view
API explorer. Generate and sign an IPA on macOS with Xcode; iOS artifacts are
not yet part of the desktop release workflow.

## 📦 Installation

### Download
Get the latest release for your platform:
- **macOS (Intel):** `ZS-API-Client-macos-intel-x64.zip`
- **macOS (Apple Silicon):** `ZS-API-Client-macos-arm64.zip`
- **Windows:** `ZS-API-Client-windows-x64-setup.exe`
- **Linux:** `ZS-API-Client-linux-x64.tar.gz`

On Windows, run the installer. On macOS, download the archive matching your
processor, then move `ZS API Client.app` to Applications. English is the initial
application language. When **System default** is explicitly selected in Settings,
the app checks the current system language at every start.

👉 [Download Latest Release](https://github.com/yeager/zscaler-api-client/releases/latest)

### From Source
```bash
# Clone repository
git clone https://github.com/yeager/zscaler-api-client.git
cd zscaler-api-client

# Install dependencies and compile application translations
pip install -r requirements.txt
python3 scripts/compile_translations.py

# Run
python zscaler_api_client.py
```

### Build standalone app
```bash
python3 -m PyInstaller --noconfirm --name "ZS API Client" \
  --add-data "translations:translations" --add-data "data:data" --add-data "assets:assets" \
  --add-data "CHANGELOG.md:." --add-data "feature_services.py:." \
  --add-data "evidence_signing.py:." --add-data "schedule_services.py:." \
  --add-data "pac_services.py:." --add-data "zscaler_config_services.py:." --add-data "zcc_profile_services.py:." \
  --collect-all cryptography --hidden-import feature_services \
  --hidden-import evidence_signing --hidden-import schedule_services \
  --hidden-import pac_services --hidden-import zscaler_config_services --hidden-import zcc_profile_services \
  zscaler_api_client.py
```

This example targets Linux and other POSIX source environments. The release
workflow contains the platform-specific Keychain backend and packaging options
for Windows and macOS.

### Linux desktop launcher

The Linux release bundle includes `packaging/linux/install.sh`. Run it from the
extracted bundle to install a per-user menu entry, application icon, and
`zs-api-client` launcher without administrator privileges.

## 🚀 Quick Start

### 1. Configure Credentials
**File → Settings** and enter your Zscaler credentials:

| API | Required Credentials |
|-----|---------------------|
| ZIA | Cloud, API Key, Username, Password |
| ZPA | Cloud, Client ID, Client Secret, Customer ID |
| ZDX | Cloud, API Key, API Secret |
| ZCC | Cloud, API Key, API Secret |
| OneAPI (all published products) | Vanity Domain, Client ID, Client Secret |

### 2. Authenticate
Select an API → Click **Authenticate**. Use **OneAPI** for the additional published products.

### 3. Explore & Test
Browse endpoints in the tree, modify parameters, and send requests!

### ZCC app profiles and forwarding settings

![ZCC app profile viewer with example configuration](screenshots/zcc-profiles.png)

1. Authenticate with **OneAPI**, or configure and authenticate a legacy **ZCC**
   connection in the main window.
2. Open **Operations → ZCC App Profiles…**, or click **ZCC Profiles** in the command bar.
3. Choose the authenticated connection and click **Load app profiles**. Optionally
   search by profile name and adjust the page size.
4. Select an app profile. The viewer identifies forwarding profiles from explicit
   IDs and the documented `onNetPolicy` object. Names are never used to infer a link.
5. Select the linked forwarding profile and configuration source, then browse
   **ZIA settings**, **ZPA settings**, **Network and trusted-network settings**,
   and **App profile details**. Expand actions to inspect every supplied field;
   double-click a value to read long text such as a PAC file in a separate window.

Embedded app-profile configuration and forwarding inventory remain separate
snapshots. The view highlights conflicting IDs, duplicate inventory IDs, missing
matches, and differing settings. **Refresh forwarding profiles** reloads inventory
while preserving the selected app profile. If a link is unresolved, another
forwarding-inventory page may contain the referenced ID.

Only the requested pages are loaded. Page numbers are omitted by default so the
server chooses its default page. Enable the individual page controls only when
you know the page numbering used by your tenant. The viewer performs bounded GET
requests through the existing transport, supports cancellation, and never writes
or deploys a configuration. It clears retained profile data on logout, connection
changes, and tenant-environment changes, and discards late responses from an old
context. Secret masking and the configured on-screen privacy mode also apply.

These are configured settings, not proof of the effective state on a particular
device. API field names, enum values, and returned configuration retain their
published spelling; the surrounding interface is localized. See the
[extraction guide](docs/ZCC_APP_PROFILE_EXTRACTION.md) for the documented response
structure and a command-line example.

### PAC files
Open **Operations → PAC Workspace** to create or update a PAC workflow. Guided
mode produces a minimal, reviewable PAC from direct-bypass patterns and gateway
failover; Advanced mode exposes the full JavaScript editor, reusable variables,
PAC-function reference, and profile controls. Hover a line in the editor for an
explanatory balloon. The verifier is deliberately static: it checks the required
`FindProxyForURL(url, host)` entry point, quoted return values, braces, default
ZIA size limit, risky DNS helpers, gateway fallback, and unresolved variables
without executing JavaScript. A preview explains common `shExpMatch(host, pattern)`
results.

For ZIA, use **Prepare ZIA validation** before upload. Uploading creates a PAC
file but does not deploy it; lifecycle actions such as `STAGE`, `DEPLOY`, and
`LKG` must be prepared and explicitly sent separately. For ZCC, first prepare
the forwarding-profile list, paste one returned profile JSON object, then prepare
its update. This preserves unrelated profile fields and avoids guessing tenant
configuration. PAC mappings correlate ZIA metadata with ZCC forwarding profiles
by hosted URL or inline PAC fingerprint, with clear confirmed, inline,
unconfigured, and unresolved states.

The workspace also includes a bundled, searchable Zscaler Cloud Enforcement Node
index. It identifies explicit Zscaler endpoints in PAC content and shows relevant
region and data-center context locally; PAC text is not sent externally. Refresh
the source catalog from the public Configuration Center with:

```bash
python3 scripts/update_zscaler_config_index.py
```

See Zscaler's [PAC overview](https://help.zscaler.com/zia/understanding-pac-file),
[PAC authoring guidance](https://help.zscaler.com/zia/writing-pac-file),
[Client Connector PAC practices](https://help.zscaler.com/zscaler-client-connector/best-practices-using-pac-files-zscaler-client-connector),
and [Configuration Center](https://config.zscaler.com/zscaler.net/cenr).

## 📋 Supported APIs

### ZIA (Zscaler Internet Access)
Web security, URL filtering, and firewall policies.
- User/Group/Department Management
- URL Categories & Lookup
- Firewall Policies
- Security Insights & Risk Scores
- Malware Protection Stats
- Sandbox File Analysis
- Admin Audit Logs

### ZPA (Zscaler Private Access)
Zero trust application access.
- Application Segments
- Server Groups & Connectors
- Access Policies
- SAML Attributes

### ZDX (Zscaler Digital Experience)
End-user experience monitoring.
- Device Health Metrics
- User Experience Scores
- Application Performance
- Web Probes & Deep Traces
- Alerts

### ZCC (Client Connector)
Device inventory, app profiles, forwarding profiles, trusted networks, and the
other operations in the current official catalog. See the [app profile extraction
guide](docs/ZCC_APP_PROFILE_EXTRACTION.md) for profile → forwarding profile → ZIA/ZPA actions.

### Additional OneAPI products
ZIdentity, Cloud/Branch Connector, EASM, AI Security, AI Guard, Cellular,
Business Insights, Event Monitoring, URBAC, and Risk360 are exposed through their
published contracts. ZIdentity, Cloud/Branch Connector, and EASM product views
select OneAPI when an operation is opened; their legacy URLs are not inferred.
Workflow Automation has no published REST contracts in this Automation Hub
snapshot and is not advertised as supported.

The [2026-12-10 API review](docs/API_REVIEW_2026-12-10.md) records exact coverage,
corrections, source limitations, and validation scope.

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Send Request |
| `Ctrl+,` | Settings |
| `Ctrl+B` | Batch Operations |
| `Ctrl+H` | Request History |
| `Ctrl+Shift+P` | PAC Workspace |
| `Ctrl+Shift+C` | Copy as cURL |
| `Ctrl+Shift+R` | Copy Response |
| `Ctrl+Q` | Quit |

## 🌍 Localization

English is the source language and the default for new installations. Existing
explicit language preferences are preserved. Select another language in
**Settings → Language**, or choose **System default** to follow the operating-system
locale. Restart the application after changing the language.

The current `main` branch has the following localization status:

| Status | Languages |
|--------|-----------|
| Complete source language | English |
| Reviewed catalog; technical names and API identifiers remain unchanged | Swedish (`sv`) |
| AI-assisted catalog; linguistic review pending | Arabic, Czech, Danish, Dutch, Finnish, French, German, Hungarian, Italian, Japanese, Korean, Norwegian Bokmål, Persian, Polish, Portuguese (Brazil), Simplified Chinese, Spanish, Turkish |

The application exposes all 20 language profiles. A catalog is compiled into a
`.qm` file only when more than 20% of its messages contain genuine translations.
Generated `.qm` files are build artifacts and are intentionally not committed; CI
creates them from the reviewable Qt `.ts` sources in [`translations/`](translations/).

To synchronize all source messages, refresh a language, and compile catalogs:

```bash
python3 scripts/sync_translation_sources.py
python3 scripts/update_translations.py --language sv --translate-fallbacks
python3 scripts/compile_translations.py
```

Repeat `--language` for additional catalogs. The synchronization step includes
runtime preset labels and callback-based messages in their actual Qt contexts.
The translation updater sends only public English UI source text to its batch
provider. It protects formatting placeholders, API names, URLs, and HTML markup;
if a provider cannot preserve markers, only plain text fragments are translated
and the protected content is reconstructed locally. Catalog checks reject lost
placeholders, changed HTML structure, and translation-provider artifacts.

## 📚 Documentation

| Reference | Official Docs |
|-----------|---------------|
| API reference and guides | [Zscaler Automation Hub](https://automate.zscaler.com) |
| OneAPI and authentication | [Understanding OneAPI](https://automate.zscaler.com/docs/api-reference-and-guides/guides/UnderstandingOneAPI) |
| Rate limits | [Product-specific limits](https://automate.zscaler.com/docs/api-reference-and-guides/guides/rate-limiting/) |
| Zscaler Configuration Center | [Cloud Enforcement Nodes](https://config.zscaler.com/zscaler.net/cenr) |

**Official SDK:** [zscaler-sdk-python](https://github.com/zscaler/zscaler-sdk-python)

## ⚠️ Disclaimer

**This software is NOT affiliated with, endorsed by, or supported by Zscaler, Inc.**

This is an independent community project. Zscaler® is a registered trademark of Zscaler, Inc.

- **NO WARRANTY:** Software provided "as is" without warranty of any kind
- **NO SUPPORT:** For Zscaler product support, contact Zscaler directly
- **USE AT YOUR OWN RISK:** Author not responsible for any damage or data loss

## 📄 License

GPL-3.0-or-later – Free software, use and modify as you wish.

## 👤 Author

**Daniel Nylander** ([@yeager](https://github.com/yeager))

## 🙏 Acknowledgments

- **Nima Samadi** – Feature suggestions (ZDX, ZCC, compliance, splash screen)
- **Zscaler** – For building an amazing zero trust platform

---

See [CHANGELOG.md](CHANGELOG.md) for version history.
