# API documentation review — 2026-12-10

Source: [Zscaler Automation Hub](https://automate.zscaler.com). The originally
supplied `automation.zscaler.com` hostname did not resolve; `automate.zscaler.com`
is the working official site.

## Verification scope

The updater now enumerates every published REST operation and GraphQL page in the
site's current content-hashed Docusaurus route manifest. It reads embedded
OpenAPI JSON as data without executing downloaded JavaScript. Every executable
REST route must yield a contract, and the independently enumerated route-path
set must match the parsed route set before the catalog can be accepted.
The bundled contract archive preserves complete official response schemas,
request schemas, server URLs, parameter constraints, examples, and operation info.

The review covers published documentation and local client behavior. No tenant
credentials were supplied, and no authenticated tenant endpoint or write operation
was exercised. Documentation agreement does not prove a feature is licensed,
enabled, or accessible to a particular tenant or API role. Published schemas can
also contain omissions; the client retains them rather than inventing fields.

## Coverage

| Product key | REST operations |
|-------------|----------------:|
| `ai-security` | 133 |
| `aiguard` | 47 |
| `bi` | 10 |
| `easm` | 11 |
| `event-monitoring` | 15 |
| `risk360` | 1 |
| `urbac` | 6 |
| `zcc` | 50 |
| `zcell` | 36 |
| `zcloudconnector` | 190 |
| `zdx` | 148 |
| `zia` | 637 |
| `zid` | 31 |
| `zpa` | 448 |
| **Total** | **1763** |

- Previous REST catalog: 1021 operations; new catalog: 1763.
- 760 new method/URL pairs and 18 superseded pairs after normalizing brace versus colon placeholders.
- 3986 documented parameters; 531 body templates.
- 150 pagination contracts with documented origins or response cursors.
- 16 operations marked deprecated upstream.
- GraphQL: 128 queries and 244 types, replacing 28 queries and 77 types.

## Findings and corrections

1. **High — incomplete refresh overwrote the REST catalog before validation.**
   Both catalogs and the full contract archive are now validated/serialized and
   staged before existing files are replaced. Regression coverage verifies a
   rejected snapshot leaves all existing artifacts untouched.
2. **High — search-index content was not a reliable API contract.** Many records
   contained a site-wide Agentic Operations announcement instead of endpoint
   documentation. The GraphQL product/path also moved to `analytics`. Published
   route assets now supply the source of truth; an unparseable route fails the
   update instead of silently dropping an operation. Minified numeric module IDs
   in scientific notation are handled and covered by regression tests.
3. **High — product menus exposed speculative or outdated operations.** Removed
   the independently hardcoded endpoint dictionaries. Product views now share
   official contracts. ZIA, ZPA, ZDX, and ZCC rebase to their legacy paths;
   ZIdentity, Cloud/Branch Connector, and EASM keep their OneAPI URLs and require
   OneAPI authentication. Guessed legacy authentication calls for those products
   and Workflow Automation are no longer sent. Workflow Automation has no REST
   contracts in this snapshot and is no longer advertised as covered.
4. **High — an explicit list request could select PATCH in catalog suggestions.**
   Explicit read-intent queries now restrict candidates to GET/HEAD/OPTIONS.
   Selecting a catalog operation from another product view switches to OneAPI,
   preventing a OneAPI URL from being paired with a legacy product token.
5. **Medium — action suffixes were corrupted or treated as variables.** The
   structured paths preserve `sns:verify`, `{id}:updatepassword`, and
   `{id}:setskipmfa`. Only colon placeholders at a path-segment boundary are
   treated as variables. Both customer-ID placeholder formats are supported.
6. **Medium — pagination origin was guessed and zero-based totalPages handling
   requested an extra page.** Origins now require an explicit default/minimum;
   zero-based termination uses the documented origin. Existing query parameters
   are retained when editor values are added.
7. **Medium — binary multipart template fields could be duplicated as text.**
   Binary fields now belong to the file picker. Required body and deprecation
   metadata are surfaced, and empty required bodies are blocked before transport.
8. **ZCC profile investigation.** Read schemas embed the forwarding profile in
   `policies[].onNetPolicy`; writes reference `forwardingProfileId`. Both ZIA and
   ZPA action lists are documented in the [extraction guide](ZCC_APP_PROFILE_EXTRACTION.md).

9. **High — authenticated API transport followed redirects by default.** API
   requests now disable redirects, so an endpoint response cannot forward the
   configured token, cookie, or request body to another destination. Authentication
   also clears a previously selected preset's required fields and path variables.
10. **Release integrity.** Publication now depends on tests of the exact tagged
    source plus all four desktop builds. Checksums use asset basenames, allowing
    `sha256sum -c SHA256SUMS` after downloading the files into one directory.

## Everyday presets

Fifty presets cover ZIA (16), ZPA (10), ZCC (9), ZDX (8), and ZIdentity (7).
Definitions resolve exact method/URL pairs against the catalog and updates fail
if a referenced operation or curated field disappears. Create/update templates
include required and commonly used fields with empty user-specific values.
The field editor can add or update query parameters, headers, and JSON body
fields while preserving existing values and JSON types. Known body-field types
and enums are checked. The raw editor remains available for nested structures.
Presets never send requests automatically; empty required body fields block Send.

## Superseded method/URL pairs

These pairs are not in the current published contract set. This list describes
changes to documentation-derived catalog coverage, not proof that the old server
routes have been disabled. Some are corrected action paths or product prefixes;
other operations have new documentation routes or changed parameters/casing.

| Method | Previous URL |
|--------|--------------|
| GET | `https://api.zsapi.net/aisecurity/airt/v1/issues` |
| GET | `https://api.zsapi.net/aisecurity/aispm/v1/assets/identities` |
| GET | `https://api.zsapi.net/aisecurity/aispm/v1/resources/guardrails` |
| GET | `https://api.zsapi.net/aisecurity/aispm/v1/resources/guardrails/:id` |
| POST | `https://api.zsapi.net/event-monitoring/subscriptions/channels/sns/verify` |
| DELETE | `https://api.zsapi.net/zcc/papi/cred/v1/delete` |
| GET | `https://api.zsapi.net/zcc/papi/cred/v1/getList` |
| POST | `https://api.zsapi.net/zcc/papi/cred/v1/save` |
| POST | `https://api.zsapi.net/ziam/admin/api/v1/users/:id/setskipmfa` |
| PUT | `https://api.zsapi.net/ziam/admin/api/v1/users/:id/updatepassword` |
| GET | `https://api.zsapi.net/zpa/mgmtconfig/v1/admin/customers/:customerId/browserAccessGroup` |
| GET | `https://api.zsapi.net/zpa/mgmtconfig/v1/admin/customers/:customerId/inspectionControls/exceptions` |
| GET | `https://api.zsapi.net/zpa/mgmtconfig/v1/admin/customers/:customerId/machineGroup/:Id` |
| GET | `https://api.zsapi.net/zpa/mgmtconfig/v1/customers/:customerId/application/host/:host_id` |
| GET | `https://api.zsapi.net/zpa/mgmtconfig/v1/customers/:customerId/policySet/rules/policyType/GLOBAL_POLICY/guest/:guest_id` |
| PUT | `https://api.zsapi.net/zpa/mgmtconfig/v1/customers/:customerId/tenant-federation/:federation_id/federation-state/:status` |
| PUT | `https://api.zsapi.net/zpa/mgmtconfig/v1/customers/:customerId/tenant-federation/:federation_id/notes` |
| PUT | `https://api.zsapi.net/zpa/mgmtconfig/v1/customers/:customerId/tenant-federation/:federation_id/provisioning-state/:status` |

## Reproduction

```bash
python3 scripts/update_api_catalog.py --cache-dir /tmp/zscaler-doc-cache
python3 -m ruff check --select F zscaler_api_client.py feature_services.py pac_services.py schedule_services.py zscaler_config_services.py evidence_signing.py scripts tests
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -q
```

Only content-hashed public JS assets are cached; the site entrypoint is always
refetched. Catalog JSON and contract-archive bytes are deterministic for the same
published snapshot. The application reads bundled data without network access.

## Validation result before release

- 267 tests passed with a successful process exit in an isolated Python 3.11.18 /
  PySide6 6.12.1 environment, matching the release workflow's Python 3.11 line.
- Runtime symbol checks and `git diff --check` passed.
- A fresh build from the published documentation snapshot produced identical
  REST JSON, GraphQL JSON, and full-contract ZIP bytes.
- Qt translation catalogs compiled successfully; generated `.qm` files were
  removed from the source checkout after the build check.
- The preset editor was rendered and visually inspected offscreen.
- Large endpoint metadata is retained by Python reference rather than copied
  recursively into Qt tree items; full schemas are attached only on selection.
  Deferred Qt widget deletion is drained between GUI tests. These changes avoid
  the problematic catalog-destruction path observed during local validation.

The GitHub Actions release adds validation of the tagged source and frozen-app
startup checks for Linux, Windows, macOS Intel, and macOS Apple Silicon. Release
assets include matching SBOMs, GitHub attestations, and portable SHA-256 sums.
