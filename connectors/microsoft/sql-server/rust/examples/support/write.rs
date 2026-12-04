// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_sql_server::{ExecuteStatementInput, StatementExecution};
use dex_connectors_sdk::{
    ConnectionRef, Mutation, MutationResult, StepAttempt, dex_retry_error,
    dex_sdk::{Context, HandlerResult},
    run_step_mutation,
};

pub fn mutate(
    operation: &impl Mutation<Input = ExecuteStatementInput, Output = StatementExecution>,
    context: &mut Context,
    input: &ExecuteStatementInput,
) -> HandlerResult<MutationResult<Option<StatementExecution>>> {
    let attempt = StepAttempt::new(context);
    run_step_mutation(
        operation,
        &attempt,
        ConnectionRef::new("microsoft-sql-server", "microsoft-sql-server"),
        input,
        None,
    )
    .into_result()
    .map_err(|retry| dex_retry_error(&retry))
}

#[cfg(test)]
pub fn scalar(
    client: &std::sync::Arc<dex_connector_microsoft_sql_server::Client>,
    sql: &str,
    input: &str,
    column: &str,
) -> serde_json::Value {
    use dex_connector_microsoft_sql_server::QueryRowsInput;
    use dex_connectors_sdk::{Call, CallId, OperationRef, Query, QueryAttempt};

    let call = Call::new(
        CallId::new("a87f73ba-7d24-4942-aa28-58dece3ca7d0"),
        ConnectionRef::new("microsoft-sql-server", "microsoft-sql-server"),
        OperationRef::new("microsoft-sql-server", "query"),
    )
    .unwrap();
    let result = client.query_rows().invoke(
        &call,
        &QueryRowsInput {
            statement: sql.into(),
            parameters: vec![input.into()],
        },
    );
    let QueryAttempt::Branch {
        branch,
        value,
        failure,
        ..
    } = result
    else {
        panic!("SQL Server fixture query did not complete");
    };
    assert_eq!(branch, "completed", "{failure:?}");
    value.rows[0][column].clone()
}
