# Wrike Python connector

This package lists, reads, creates, updates, and deletes Wrike tasks. Task results contain the ID, title, and status. Go-recorded conformance verifies provider requests, branches, retries, and creation checkpoints.

Create a Permanent Access Token under **profile > Apps & Integrations > API** and save it as `api_token` in Dex Web Connections. Leave `baseUrl` blank for the US host or set `https://app-eu.wrike.com/api/v4` for an EU account. See the [connection guide](../README.md) and [runnable example](examples/task_inspection/README.md). Live provider authorization remains unverified.

Use `new_list_tasks_step`, `new_create_task_step`, `new_update_task_step`,
and `new_delete_task_step` for typed Steps. Custom
`new_connection_with_operations` bindings take all five operations as
keyword arguments. `wrikemock.Mock` provides scripted defaults.
