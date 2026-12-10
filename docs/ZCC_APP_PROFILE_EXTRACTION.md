# Extract a ZCC app profile and its forwarding configuration

For the interactive viewer, open **Operations → ZCC App Profiles…**. See the
[viewer instructions](../README.md#zcc-app-profiles-and-forwarding-settings) for
connection selection, configuration sources, page controls, and privacy behavior.
The steps below describe the underlying read operations.

Use the ZCC product view with legacy Client Connector credentials, or the OneAPI
view with OneAPI credentials. The paths below include the OneAPI `/zcc` prefix;
the legacy ZCC view removes that prefix and uses the configured Mobile Portal host.
All operations in this guide are GET requests.

1. Open `GET /zcc/papi/public/v1/application-profiles`. Its documented query
   fields include `page`, `pageSize`, `search`, `searchType`, and `deviceType`.
   Review the API Guide before selecting search values. Fetch all relevant pages;
   the published schema does not establish a page origin for this operation, so
   the client does not guess an automatic pagination origin.
2. Select the app profile by its exact `id` and platform. Names can repeat.
   `GET /zcc/papi/public/v1/application-profiles/{profileId}` also retrieves a
   specific profile, but its published response schema is only `object`; do not
   assume every field from the list schema will appear in that response.
3. In the list response, inspect `policies[].onNetPolicy`. This is the documented
   `PublicWebForwardingProfileContract`, including `id`, `name`, trusted-network
   criteria, `forwardingProfileActions` (ZIA), and `forwardingProfileZpaActions`
   (ZPA). Retain every action; there can be different actions by network context.
4. If separate forwarding-profile inventory is needed, open
   `GET /zcc/papi/public/v1/webForwardingProfile/listByCompany` and match its
   `id` to `onNetPolicy.id`. Do not infer the association from names.

The app-profile **write** contract uses `forwardingProfileId`. The documented
**list response** embeds the forwarding profile under `onNetPolicy`; these are
different representations. Missing `onNetPolicy` means the supplied response
does not establish the association, not that no forwarding profile is configured.

For example, after exporting a complete list response to a local JSON file:

```bash
jq --arg id 'APP_PROFILE_ID' '
  .policies[]
  | select((.id | tostring) == $id)
  | {
      appProfileId: .id,
      appProfileName: .name,
      deviceType,
      forwardingProfile: (
        if (.onNetPolicy | type) == "object" then
          .onNetPolicy | {
            id, name,
            ziaActions: .forwardingProfileActions,
            zpaActions: .forwardingProfileZpaActions
          }
        else null end
      )
    }
' application-profiles.json
```

For PAC correlation, forwarding-profile ZIA actions can contain `customPac` and
`systemProxyData.pacURL`. The PAC Workspace accepts forwarding-profile inventory
and correlates these references with supplied ZIA PAC metadata. App-profile
configuration describes policy intent; confirming the effective configuration
of a particular device requires separate device evidence.

Official contracts, also bundled under **API Guide → View full API contract**:

- [List application profiles](https://automate.zscaler.com/docs/api-reference-and-guides/api-reference/zcc/public-api-controller/retrieves-the-list-of-application-profile-policies)
- [Retrieve a specific profile](https://automate.zscaler.com/docs/api-reference-and-guides/api-reference/zcc/public-api-controller/retrieves-the-list-of-policies-for-application-profiles)
- [List forwarding profiles](https://automate.zscaler.com/docs/api-reference-and-guides/api-reference/zcc/public-api-controller/gets-the-list-of-forwarding-profiles-by-company)
- [App-profile write contract](https://automate.zscaler.com/docs/api-reference-and-guides/api-reference/zcc/public-api-controller/adds-or-updates-a-policy-or-app-profile-for-the-company-by-platform)
