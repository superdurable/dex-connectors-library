# Facebook Lead Ads connector for Rust

Create a Dex Web connection named `facebook-lead-ads` with a Page access token as described in the [connector README](../README.md). The Worker resolves the token for each request. The default timeout is 15 seconds and the default response limit is 1 MiB.

| Flow | Request | Output |
| --- | --- | --- |
| [getLead](examples/get_lead.rs) | Numeric lead ID | `LeadMetadata` |
| [listLeadForms](examples/list_lead_forms.rs) | Numeric Page ID and optional cursor | `LeadFormsPage` |
| [listLeads](examples/list_leads.rs) | Numeric form ID and optional cursor | `LeadsPage` |

A blank cursor starts at the first page. Each list query returns up to 100 records and a continuation cursor. Use the cursor as supplied, up to 4096 UTF-8 bytes. Lead records contain identity metadata. A response containing the Page token selects `defect`.

## Run locally

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. From this directory run the Go-recorded scenarios and local HTTP provider tests through real Dex Workers.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --all-targets --locked
```

With the named Page connection available in the project, start the lead inspection Worker.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --example get_lead
```

Generate and lint the FDG 2.0 graph for each example.

```sh
dexcli visualize examples/get_lead.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/facebook-lead-ads-rust-get_lead
dexcli visualize examples/list_lead_forms.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/facebook-lead-ads-rust-list_lead_forms
dexcli visualize examples/list_leads.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/facebook-lead-ads-rust-list_leads
```

The single-file analyzer leaves the external Query Step unresolved. The Worker tests exercise its transition to the return Step.
