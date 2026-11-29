# Facebook Lead Ads TypeScript connector

Read a Page of form IDs, names, and statuses with `listLeadForms`, or one lead's ID, form ID, ad ID, and creation time with `getLead`. The connector never requests lead answers. The static `facebook-lead-ads` connection uses a Page access token; see the [connector README](../README.md) for Meta setup and the [runnable Flow](examples/lead-forms/README.md) for Dex usage. The package replays the Go-recorded provider scenarios.

The [form leads example](examples/form-leads/README.md) uses `listLeads`. Read one page of lead IDs, form IDs, ad IDs, and creation times.

The lead-forms Worker also serves the [lead inspection Flow](examples/lead-forms/lead-inspection.ts). Supply a numeric lead ID to retrieve its ID, form ID, optional ad ID, and creation time. Pagination cursors in either list operation can contain up to 4096 UTF-8 bytes.
