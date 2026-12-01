# Amazon Redshift Python package

`Client.get_statement_result()` binds the signed result-page Query. `GetStatementResultInput` holds `statement_id` and `next_token` (blank for the first page). `StatementResultPage` contains `records`, `total_num_rows`, and `next_token`. See the [connector guide](../README.md) for configuration and IAM permissions. The [runnable examples](examples/statement_results/README.md) exercise a real Dex Worker with a local provider fixture. Live AWS access has not been verified.

Version 0.2.0 adds statement submission, status lookup, paginated listing, and cancellation. Submission retries use the same Redshift client token. Custom connection bindings supply all five operations. The generated mock connection provides a default answer for each operation.
