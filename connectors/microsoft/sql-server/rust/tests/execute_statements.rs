// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_sql_server::{
    Client, Config, Credentials, Encryption, ExecuteStatementInput, QueryRowsInput,
    StatementExecution,
};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, Mutation, MutationAttempt, OperationRef, Query,
    QueryAttempt, SecretString, StaticCredentialProvider,
};
use serde_json::json;
use std::{collections::HashMap, sync::Arc, time::Duration};
use uuid::Uuid;

const CONNECTOR: &str = "microsoft-sql-server";

#[test]
fn refuses_invalid_writes_before_resolving_credentials() {
    let client = client(
        Config {
            host: "127.0.0.1".into(),
            database: "fixture".into(),
            user: "fixture".into(),
            ..Config::default()
        },
        "",
    );
    for (statement, key_placeholder, max_rows) in [
        ("SELECT 1", 0, None),
        ("UPDATE dbo.ledger SET n = 1; COMMIT", 0, None),
        ("UPDATE dbo.ledger SET n = 1", 0, Some(-1)),
        ("UPDATE dbo.ledger SET n = @p1", 2, None),
    ] {
        let mut input = write(statement, max_rows, false);
        input.idempotency_key_placeholder = key_placeholder;
        assert_branch(
            invoke(&client, &input),
            "defect",
            Some(FailureKind::Validation),
        );
    }
    assert_branch(
        invoke(
            &client,
            &write("UPDATE dbo.ledger SET n = 1", Some(0), false),
        ),
        "defect",
        Some(FailureKind::Authentication),
    );
}

#[test]
#[ignore = "requires the scripted encrypted TDS fixture"]
fn enforces_write_limits_and_classifies_commit_responses() {
    let client = fixture();
    let counts = "UPDATE dbo.fixture_trigger_counts SET n = 1";
    let completed = assert_branch(
        invoke(&client, &write(counts, Some(3), false)),
        "completed",
        None,
    );
    assert_eq!(completed.rows_affected, 3);
    assert!(completed.rows.is_empty());
    assert_branch(
        invoke(&client, &write(counts, Some(2), false)),
        "limitExceeded",
        Some(FailureKind::Conflict),
    );
    assert_branch(
        invoke(&client, &write(counts, None, true)),
        "defect",
        Some(FailureKind::Validation),
    );
    assert_branch(
        invoke(
            &client,
            &write(
                "UPDATE dbo.fixture_large SET n = 1 OUTPUT inserted.n",
                None,
                true,
            ),
        ),
        "limitExceeded",
        Some(FailureKind::ResponseTooLarge),
    );
    assert_branch(
        invoke(
            &client,
            &write(
                "UPDATE dbo.fixture_extra SET n = 1 OUTPUT inserted.n",
                None,
                true,
            ),
        ),
        "invalidResponse",
        Some(FailureKind::Protocol),
    );
    assert_branch(
        invoke(
            &client,
            &write("UPDATE dbo.fixture_missing SET n = 1", None, false),
        ),
        "providerRejected",
        Some(FailureKind::NotFound),
    );
    let unknown = invoke(
        &client,
        &write("UPDATE dbo.fixture_unknown_commit SET n = 1", None, false),
    );
    assert!(
        matches!(unknown, MutationAttempt::Retry { failure, .. } if failure.kind == FailureKind::Availability)
    );
    let rejected = invoke(
        &client,
        &write("UPDATE dbo.fixture_reject_commit SET n = 1", None, false),
    );
    assert!(matches!(&rejected, MutationAttempt::Branch { receipt, .. }
        if receipt.metadata.get("errorNumber").is_some_and(|number| number == "3902")));
    assert_branch(rejected, "providerRejected", Some(FailureKind::Conflict));
}

#[test]
#[ignore = "requires a native SQL Server with the dedicated example ledger"]
fn native_affected_row_limit_rolls_back_output_and_the_write() {
    let client = fixture();
    let order = "sql-server-java-fixture";
    let mut input = write(
        "UPDATE dbo.refund_ledger SET amount_usd = 999.99 OUTPUT inserted.amount_usd AS amount_usd WHERE order_id = @p1",
        Some(0),
        true,
    );
    input.parameters = vec![json!(order)];
    assert_branch(
        invoke(&client, &input),
        "limitExceeded",
        Some(FailureKind::Conflict),
    );
    let result = client.query_rows().invoke(
        &call("query"),
        &QueryRowsInput {
            statement: "SELECT amount_usd FROM dbo.refund_ledger WHERE order_id = @p1".into(),
            parameters: vec![json!(order)],
        },
    );
    let QueryAttempt::Branch {
        branch,
        value,
        failure,
        ..
    } = result
    else {
        panic!("expected the persisted ledger balance");
    };
    assert_eq!(branch, "completed", "{failure:?}");
    assert_eq!(value.rows[0]["amount_usd"], "17.30");
}

fn write(
    statement: &str,
    max_rows_affected: Option<i64>,
    returns_output_rows: bool,
) -> ExecuteStatementInput {
    ExecuteStatementInput {
        statement: statement.into(),
        parameters: vec![],
        idempotency_key_placeholder: 0,
        max_rows_affected,
        returns_output_rows,
    }
}

fn invoke(
    client: &Arc<Client>,
    input: &ExecuteStatementInput,
) -> MutationAttempt<StatementExecution> {
    client.execute_statement().invoke(&call("execute"), input)
}

fn call(operation: &str) -> Call<'static> {
    Call::new(
        CallId::new(Uuid::new_v4().to_string()),
        ConnectionRef::new(CONNECTOR, CONNECTOR),
        OperationRef::new(CONNECTOR, operation),
    )
    .unwrap()
}

fn assert_branch(
    result: MutationAttempt<StatementExecution>,
    expected: &str,
    kind: Option<FailureKind>,
) -> StatementExecution {
    let MutationAttempt::Branch {
        branch,
        value,
        failure,
        ..
    } = result
    else {
        panic!("expected {expected}, got {result:?}");
    };
    assert_eq!(branch, expected, "{failure:?}");
    assert_eq!(failure.map(|failure| failure.kind), kind);
    value
}

fn fixture() -> Arc<Client> {
    let setting = |name| std::env::var(format!("SQLSERVER_CONNECTOR_TEST_{name}")).unwrap();
    client(
        Config {
            host: setting("HOST"),
            port: setting("PORT").parse().unwrap(),
            database: setting("DATABASE"),
            user: setting("USER"),
            encrypt: Encryption::parse(&setting("ENCRYPT")).unwrap(),
            statement_timeout: Duration::from_secs(3),
            max_rows: 2,
            max_response_bytes: 1024,
            ..Config::default()
        },
        &setting("PASSWORD"),
    )
}

fn client(config: Config, password: &str) -> Arc<Client> {
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        ConnectionRef::new(CONNECTOR, CONNECTOR),
        Credentials {
            password: SecretString::new(password),
        },
    )]));
    Arc::new(Client::new(config, Arc::new(credentials)).unwrap())
}
