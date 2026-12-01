# Microsoft Excel TypeScript connector

`@superdurable/connector-microsoft-excel` implements `getTableRows`, `getValues`, `updateValues`, and `appendTableRows` using Microsoft Graph workbook APIs. It uses the manifest-generated OAuth refresh declaration and Connector SDK 0.12.0. The connection name in the checked in example is `approvals`.

The [runnable example](examples/approval-decision/README.md) registers nine Dex Flows, one per operation. Its integration test runs them through a real `dexcli dev` Worker and Client against an inert Graph fixture. Go-recorded [conformance scenarios](../../../../conformance/connectors/microsoft/excel/scenarios.json) check provider requests, branches, Retry, uncertainty, and the append send cap: an unknown append outcome is resent after a key column miss until `maxSends` (default 3), then selects `uncertain`.

Install and verify from this directory:

```sh
npm ci
npm run check
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:40660 npm run test:integration
```

Create the Microsoft work or school OAuth connection in Dex Web using the [connector authorization guide](../README.md). The `maxResponseBytes` and `maxCells` settings use their manifest defaults when blank. The TypeScript package does not add a visible configuration field or change Connector Studio, React primitives, or the directory UI.

Live Microsoft authorization and workbook requests have not been verified for this TypeScript port.

A1 addresses use ASCII case conversion and Go's whitespace rules. Numeric Graph cell values are accepted as JavaScript doubles, including finite values above `2^53`; row and column counts still require integer JSON literals.

Custom operation bindings upgrading to version 0.2.0 must supply all nine operations. The built-in client binds them automatically.
