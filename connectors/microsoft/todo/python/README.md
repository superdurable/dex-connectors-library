# Microsoft To Do for Dex Python

This package implements all six read queries from the [Microsoft To Do connector](../README.md). It uses delegated Microsoft Graph `Tasks.Read` authorization through the project connection and follows bounded collection pagination. Import `Client`, the typed inputs, and the generated Step factories from `dex_connectors.microsoft_todo`.

Version 0.2.0 includes `getTaskList`, `getTask`, `listLinkedResources`, and `getLinkedResource`. Bind those four operations along with the original two when building a connection from custom operations through `new_connection_with_operations`. Application code using the connector client or a project connection can bind both original list Steps as before.

Run `uv run --project connectors/microsoft/todo/python pytest connectors/microsoft/todo/python/tests` from the repository root. Live Microsoft authorization is not included in the local tests.
