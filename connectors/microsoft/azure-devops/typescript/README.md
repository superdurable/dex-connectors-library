# Azure DevOps TypeScript connector

This package implements `listProjects`, `getWorkItem`, and `queryWorkItems` for Dex TypeScript Flows. It replays the Go-recorded requests, branches, retry decisions, and typed outputs. Project results contain only ID, name, state, page size, and offset; work item results contain only ID, title, state, and type.

Sign in to [Azure DevOps](https://dev.azure.com/), open your organization, and copy its URL into Dex `baseUrl`. Under user settings > Personal access tokens > New Token, create an organization-scoped PAT with Project and Team (Read) and Work Items (Read) scopes. Save the one-time token in Dex secret `personal_access_token`. See the [connector README](../README.md) and [runnable example](examples/project-discovery/README.md). Live provider authorization remains unverified.

The [work item query example](examples/work-item-query/README.md) uses `queryWorkItems`. Run a flat WIQL SELECT and return the matching work item IDs in provider order.
