# Amazon Lambda TypeScript connector

The `getFunction` Query reads a Lambda function name and ARN. Configure AWS Region and signing credentials as described in the [connector README](../README.md). The [runnable Flow](examples/function-lookup/README.md) exercises a real Dex Worker and local provider fixture. Live AWS access has not been verified.

The [function management examples](examples/function-lookup/) list a page, update an absolute description, and delete an explicitly named function in separate Flows. Custom operation bindings must now supply all four operations. The provider client and generated mock include all four.
