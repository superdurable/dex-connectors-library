// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[path = "../examples/support/fixture.rs"]
mod fixture;

use dex_connector_mysql::{
    Client, Config, Credentials, ExecuteStatementInput, QueryRowsInput, StatementExecution,
};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, Mutation, MutationAttempt, OperationRef, Query,
    QueryAttempt, StaticCredentialProvider, run_mutation,
};
use serde_json::{Value, json};
use std::{collections::HashMap, sync::Arc};

#[test]
fn rejects_invalid_writes_before_resolving_credentials() {
    let client = Arc::new(
        Client::new(
            Config {
                host: "localhost".into(),
                database: "fixture".into(),
                user: "fixture".into(),
                ..Config::default()
            },
            Arc::new(StaticCredentialProvider::<Credentials>::new(HashMap::new())),
        )
        .unwrap(),
    );
    let operation = client.execute_statement();
    for sql in [
        "COMMIT",
        "TRUNCATE TABLE fixture",
        "SELECT 1",
        "/*M! DELETE FROM fixture */",
        "LOAD DATA LOCAL INFILE 'fixture' INTO TABLE fixture",
    ] {
        assert!(
            matches!(operation.invoke(&call("execute"), &input(sql, vec![], 0, None)),
            MutationAttempt::Branch { branch, failure: Some(failure), .. }
            if branch == "defect" && failure.kind == FailureKind::Validation)
        );
    }
    for value in [
        input("INSERT INTO fixture VALUES (?)", vec![], 2, None),
        input("INSERT INTO fixture VALUES (1)", vec![], 0, Some(-1)),
    ] {
        assert!(matches!(operation.invoke(&call("execute"), &value),
            MutationAttempt::Branch { branch, failure: Some(failure), .. }
            if branch == "defect" && failure.kind == FailureKind::Validation));
    }
    assert!(matches!(client.execute_statement_non_idempotent().invoke(
        &call("executeNonIdempotent"), &input("INSERT INTO fixture VALUES (1)", vec![], 0, None)),
        MutationAttempt::Branch { branch, failure: Some(failure), .. }
        if branch == "defect" && failure.kind == FailureKind::LocalDefect));
}

#[test]
#[ignore = "requires a native loopback MySQL fixture configured with MYSQL_CONNECTOR_TEST_*"]
fn repeat_safe_upsert_preserves_the_ledger_and_rolls_back_on_limit()
-> Result<(), Box<dyn std::error::Error>> {
    let (client, seed) = fixture::refund_fixture(None)?;
    let order = format!("{seed}-mutation");
    let operation = client.execute_statement();
    let insert = input(
        "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?, ?, ?) \
        ON DUPLICATE KEY UPDATE refund_id = LAST_INSERT_ID(refund_id)",
        vec![json!(order), json!("91.40")],
        3,
        Some(1),
    );
    let mutation_call = call("execute");
    let first = completed(&operation, &mutation_call, &insert);
    let replay = completed(&operation, &mutation_call, &insert);
    assert_eq!(first.rows_affected, 1);
    assert_eq!(first.warning_count, 0);
    assert!(first.last_insert_id.parse::<u64>()? > 0);
    assert_eq!(replay.rows_affected, 0);
    assert_eq!(replay.last_insert_id, first.last_insert_id);
    assert!(replay.rows.is_empty());
    let update = input(
        "UPDATE refund_ledger SET amount_usd = ? WHERE order_id = ?",
        vec![json!("19.12"), json!(order)],
        0,
        Some(0),
    );
    let result = run_mutation(&operation, &mutation_call, &update)
        .into_result()
        .unwrap();
    assert_eq!(result.branch, "limitExceeded");
    assert_eq!(result.failure.unwrap().kind, FailureKind::Conflict);
    let duplicate = input(
        "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?, ?, ?)",
        vec![json!(order), json!("1.01")],
        3,
        None,
    );
    let result = run_mutation(&operation, &mutation_call, &duplicate)
        .into_result()
        .unwrap();
    assert_eq!(result.branch, "providerRejected");
    assert_eq!(result.failure.unwrap().kind, FailureKind::Conflict);
    assert_eq!(result.receipt.metadata["errorNumber"], "1062");
    assert_eq!(
        scalar(
            &client,
            "SELECT amount_usd AS val FROM refund_ledger WHERE order_id=?",
            &order
        ),
        "91.40"
    );
    assert_eq!(
        scalar(
            &client,
            "SELECT COUNT(*) AS val FROM refund_ledger WHERE order_id=?",
            &order
        ),
        "1"
    );
    Ok(())
}

#[test]
#[ignore = "requires the dedicated MariaDB fixture and RETURNING support"]
fn maria_db_returning_preserves_rows_and_rolls_back_on_overflow()
-> Result<(), Box<dyn std::error::Error>> {
    let (client, seed) = fixture::refund_fixture(None)?;
    let operation = client.execute_statement();
    let insert_sql =
        "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?, ?, UUID())";
    let order = format!("{seed}-returning");
    let mutation_call = call("execute");
    let output = completed(
        &operation,
        &mutation_call,
        &input(
            &format!("{insert_sql} RETURNING refund_id, amount_usd"),
            vec![json!(order), json!("72.30")],
            0,
            Some(1),
        ),
    );
    assert_eq!(output.rows_affected, 1);
    assert_eq!(output.columns[0].type_name, "UNSIGNED BIGINT");
    assert_eq!(output.rows[0]["amount_usd"], "72.30");
    assert_eq!(
        scalar(
            &client,
            "SELECT amount_usd AS val FROM refund_ledger WHERE order_id=?",
            &order
        ),
        "72.30"
    );

    let over_limit = format!("{seed}-overflow");
    let result = run_mutation(
        &operation,
        &mutation_call,
        &input(
            &format!("{insert_sql} RETURNING REPEAT('x', 1100000) AS large_value"),
            vec![json!(over_limit), json!("72.30")],
            0,
            None,
        ),
    )
    .into_result()
    .unwrap();
    assert_eq!(result.branch, "limitExceeded");
    assert_eq!(result.failure.unwrap().kind, FailureKind::ResponseTooLarge);
    assert_eq!(
        scalar(
            &client,
            "SELECT COUNT(*) AS val FROM refund_ledger WHERE order_id=?",
            &over_limit
        ),
        "0"
    );
    Ok(())
}

fn input(
    sql: &str,
    parameters: Vec<Value>,
    key: usize,
    limit: Option<i64>,
) -> ExecuteStatementInput {
    ExecuteStatementInput {
        statement: sql.into(),
        parameters,
        idempotency_key_placeholder: key,
        max_rows_affected: limit,
    }
}

fn completed(
    operation: &impl Mutation<Input = ExecuteStatementInput, Output = StatementExecution>,
    mutation_call: &Call<'_>,
    input: &ExecuteStatementInput,
) -> StatementExecution {
    let result = run_mutation(operation, mutation_call, input)
        .into_result()
        .unwrap();
    assert_eq!(result.branch, "completed", "{:?}", result.failure);
    assert_eq!(
        result.receipt.idempotency_key.as_str(),
        mutation_call.id.as_str()
    );
    result.value.unwrap()
}

fn call(operation: &str) -> Call<'static> {
    Call::new(
        CallId::new(uuid::Uuid::new_v4().to_string()),
        ConnectionRef::new("mysql", "mysql"),
        OperationRef::new("mysql", operation),
    )
    .unwrap()
}

fn scalar(client: &Arc<Client>, sql: &str, parameter: &str) -> Value {
    let QueryAttempt::Branch {
        branch,
        value,
        failure,
        ..
    } = client.query_rows().invoke(
        &call("query"),
        &QueryRowsInput {
            statement: sql.into(),
            parameters: vec![json!(parameter)],
        },
    )
    else {
        panic!("expected read result");
    };
    assert_eq!(branch, "completed", "{failure:?}");
    value.rows[0]["val"].clone()
}
