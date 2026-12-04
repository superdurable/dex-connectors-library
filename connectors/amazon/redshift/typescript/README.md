# Amazon Redshift TypeScript package

`AmazonRedshiftClient.getStatementResult()` binds the signed result-page Query. `GetStatementResultInput` holds `statementId` and `nextToken` (blank for the first page). `StatementResultPage` contains `records`, `totalNumRows`, and `nextToken`. See the [connector guide](../README.md) for configuration and IAM permissions. The [runnable examples](examples/statement-results/README.md) exercise a real Dex Worker with a local provider fixture. Live AWS access has not been verified.

Version 0.2.0 adds statement submission, status lookup, paginated listing, and cancellation. Submission retries use the same Redshift client token. Custom connection bindings supply all five operations. The generated mock connection provides a default answer for each operation.
