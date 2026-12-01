# Microsoft To Do for Dex TypeScript

This package implements all six read queries from the [Microsoft To Do connector](../README.md). Import `MicrosoftTodoClient`, typed inputs, and generated Step factories from `@superdurable/connector-microsoft-todo`. The project connection uses delegated Graph `Tasks.Read` authorization.

Version 0.2.0 includes `getTaskList`, `getTask`, `listLinkedResources`, and `getLinkedResource`. Bind those four operations along with the original two when building a connection from custom operations through `newConnectionWithOperations`. Application code using the connector client or a project connection can bind both original list Steps as before.

`npm run check --prefix connectors/microsoft/todo/typescript` verifies types, lint, tests, and build. Live Microsoft authorization is not included in local tests.
