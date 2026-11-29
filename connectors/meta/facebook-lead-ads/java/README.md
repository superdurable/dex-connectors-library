# Facebook Lead Ads connector for Java

Create a Dex Web connection named `facebook-lead-ads` with a Page access token as described in the [connector README](../README.md). The Worker resolves the token for each request. The default timeout is 15 seconds and the default response limit is 1 MiB.

| Flow | Request | Output |
| --- | --- | --- |
| [getLead](examples/io/superdurable/dexconnectors/facebookleadads/GetLeadFlow.java) | Numeric lead ID | `LeadMetadata` |
| [listLeadForms](examples/io/superdurable/dexconnectors/facebookleadads/ListLeadFormsFlow.java) | Numeric Page ID and optional cursor | `LeadFormsPage` |
| [listLeads](examples/io/superdurable/dexconnectors/facebookleadads/ListLeadsFlow.java) | Numeric form ID and optional cursor | `LeadsPage` |

A blank cursor starts at the first page. Each list query returns up to 100 records and a continuation cursor. Use the cursor as supplied, up to 4096 UTF-8 bytes. Lead records contain identity metadata. A response containing the Page token selects `defect`.

## Run locally

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. From this directory run the Go-recorded scenarios and local HTTP provider tests through real Dex Workers.

```sh
./gradlew --include-build ../../../../sdkjava test dexDevTest
```

With the named Page connection available in the project, start the Worker for all three queries.

```sh
./gradlew --include-build ../../../../sdkjava facebookLeadAdsWorker
```

Generate and lint the FDG 2.0 graph for each example.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/facebookleadads/GetLeadFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/facebook-lead-ads-java-get_lead
dexcli visualize examples/io/superdurable/dexconnectors/facebookleadads/ListLeadFormsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/facebook-lead-ads-java-list_lead_forms
dexcli visualize examples/io/superdurable/dexconnectors/facebookleadads/ListLeadsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/facebook-lead-ads-java-list_leads
```

The single-file analyzer leaves the external Query Step unresolved. The Worker tests exercise its transition to the return Step.
