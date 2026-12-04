// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_postgresql::{
    Client, Config, ExecuteStatementInput, QueryRowsInput, StatementExecution,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, OperationRef, Query,
    QueryAttempt, connectormock::ReplayStepAttempt,
};
use serde_json::{Value, json};
use std::sync::Arc;
use support::{CommitDisconnect, fixture_client, fixture_config, fixture_connection};

const CALL_ID: &str = "af127242-4a7a-4f18-8733-9bfa765d6670";

#[test]
fn validates_write_limits_and_final_placeholder_before_connecting() {
    let client = fixture_client(
        Config {
            host: "127.0.0.1".into(),
            database: "fixture".into(),
            user: "fixture".into(),
            ..Config::default()
        },
        "never-used",
    );
    let operation = client.execute_statement();
    let call = call("execute");
    for (limit, key_placeholder) in [(Some(-1), 0), (None, 2)] {
        let mut input = input("select 1");
        input.max_rows_affected = limit;
        input.idempotency_key_placeholder = key_placeholder;
        rejected(
            operation.invoke(&call, &input),
            "defect",
            FailureKind::Validation,
            None,
        );
    }
}

#[test]
#[ignore = "requires a password-authenticated PostgreSQL fixture"]
fn bounds_writes_and_commits_exact_results() {
    let (config, password) = fixture_config();
    let client = fixture_client(config, &password);
    let table = table_name();
    completed(write(
        &client,
        input(format!(
            "create table {table} (entry uuid primary key, amount numeric)"
        )),
    ));

    let mut insert = input(format!(
        "insert into {table} values ($2, $1) on conflict do nothing returning entry, amount"
    ));
    insert.parameters = vec![json!("12.300")];
    insert.idempotency_key_placeholder = 2;
    let output = completed(write(&client, insert.clone()));
    assert_eq!(output.command, "INSERT");
    assert_eq!(output.rows_affected, 1);
    assert_eq!(
        json!(output.rows),
        json!([{"entry":CALL_ID,"amount":"12.300"}])
    );
    assert_eq!(completed(write(&client, insert)).rows_affected, 0);

    let mut too_many = input(format!("update {table} set amount = 0"));
    too_many.max_rows_affected = Some(0);
    rejected(
        write(&client, too_many),
        "limitExceeded",
        FailureKind::Conflict,
        None,
    );
    let oversized = input(format!(
        "update {table} set amount = 0 returning repeat('x',2000) as payload"
    ));
    rejected(
        write(&client, oversized),
        "limitExceeded",
        FailureKind::ResponseTooLarge,
        None,
    );
    rejected(
        write(
            &client,
            input(format!("insert into {table} values ('{CALL_ID}', 0)")),
        ),
        "providerRejected",
        FailureKind::Conflict,
        Some("23505"),
    );

    assert_eq!(
        scalar(&client, &format!("select amount as value from {table}")),
        "12.300"
    );
    completed(write(&client, input(format!("drop table {table}"))));
}

#[test]
#[ignore = "requires a plaintext password-authenticated PostgreSQL fixture on loopback"]
fn repeats_only_safe_statements_after_losing_commit_acknowledgement() {
    let (config, password) = fixture_config();
    assert_eq!(
        config.host, "127.0.0.1",
        "the fault relay listens only on loopback"
    );
    let client = fixture_client(config, &password);
    let table = table_name();
    completed(write(
        &client,
        input(format!(
            "create table {table} (id integer primary key, total integer)"
        )),
    ));
    let upsert = input(format!(
        "insert into {table} values (1, 17) on conflict (id) do update set total = 17"
    ));
    let (proxy, database) = relay_client(&password);
    assert!(
        matches!(write(&database, upsert.clone()), MutationAttempt::Retry { failure, .. }
        if failure.kind == FailureKind::Transport)
    );
    proxy.confirm_commit();
    assert_eq!(
        scalar(&client, &format!("select total as value from {table}")),
        17
    );
    completed(write(&client, upsert));
    assert_eq!(
        scalar(&client, &format!("select count(*) as value from {table}")),
        "1"
    );

    let add = input(format!("update {table} set total = total + 1"));
    let (proxy, database) = relay_client(&password);
    let first = ReplayStepAttempt::new("postgresql-write-conformance", 1, None).unwrap();
    let call = fenced_call(&first);
    assert!(
        matches!(database.execute_statement_non_idempotent().invoke(&call, &add),
        MutationAttempt::Uncertain { failure, .. } if failure.kind == FailureKind::Transport)
    );
    proxy.confirm_commit();
    assert_eq!(
        scalar(&client, &format!("select total as value from {table}")),
        18
    );

    let retry =
        ReplayStepAttempt::new("postgresql-write-conformance", 2, first.written_heartbeat())
            .unwrap();
    assert!(matches!(
        client
            .execute_statement_non_idempotent()
            .invoke(&fenced_call(&retry), &add),
        MutationAttempt::Uncertain { .. }
    ));
    assert_eq!(
        scalar(&client, &format!("select total as value from {table}")),
        18
    );
    completed(write(&client, input(format!("drop table {table}"))));
}

#[test]
#[ignore = "requires a password-authenticated PostgreSQL fixture"]
fn fenced_statement_retries_after_postgresql_proves_commit_rolled_back() {
    let (config, password) = fixture_config();
    let client = fixture_client(config, &password);
    let ledger = table_name();
    let permit = table_name();
    let check = table_name();
    for sql in [
        format!("create table {ledger} (total integer not null)"),
        format!("insert into {ledger} values (18)"),
        format!("create table {permit} (allowed boolean not null)"),
        format!("insert into {permit} values (false)"),
        format!(
            "create function {check}() returns trigger language plpgsql as $body$
            begin
                if not (select allowed from {permit}) then raise sqlstate '40001'; end if;
                return null;
            end;
        $body$"
        ),
        format!(
            "create constraint trigger check_commit after update on {ledger}
            deferrable initially deferred for each row execute function {check}()"
        ),
    ] {
        completed(write(&client, input(sql)));
    }
    let change = input(format!("update {ledger} set total = total + 1"));
    let first = ReplayStepAttempt::new("postgresql-proven-rollback", 1, None).unwrap();
    let first_result = client
        .execute_statement_non_idempotent()
        .invoke(&fenced_call(&first), &change);
    assert!(
        matches!(first_result, MutationAttempt::Retry { failure, .. }
        if failure.kind == FailureKind::Conflict && failure.message.contains("40001"))
    );
    assert_eq!(
        scalar(&client, &format!("select total as value from {ledger}")),
        18
    );

    completed(write(
        &client,
        input(format!("update {permit} set allowed = true")),
    ));
    let retry =
        ReplayStepAttempt::new("postgresql-proven-rollback", 2, first.written_heartbeat()).unwrap();
    assert_eq!(
        completed(
            client
                .execute_statement_non_idempotent()
                .invoke(&fenced_call(&retry), &change)
        )
        .rows_affected,
        1
    );
    assert_eq!(
        scalar(&client, &format!("select total as value from {ledger}")),
        19
    );
    for sql in [
        format!("drop table {ledger}"),
        format!("drop table {permit}"),
        format!("drop function {check}()"),
    ] {
        completed(write(&client, input(sql)));
    }
}

fn relay_client(password: &str) -> (CommitDisconnect, Arc<Client>) {
    let (mut config, _) = fixture_config();
    let proxy = CommitDisconnect::start(config.port, false);
    config.port = proxy.port();
    (proxy, fixture_client(config, password))
}

fn input(statement: impl Into<String>) -> ExecuteStatementInput {
    ExecuteStatementInput {
        statement: statement.into(),
        parameters: Vec::new(),
        idempotency_key_placeholder: 0,
        max_rows_affected: None,
    }
}

fn scalar(client: &Arc<Client>, statement: &str) -> Value {
    let QueryAttempt::Branch {
        branch,
        value,
        failure,
        ..
    } = client.query_rows().invoke(
        &call("query"),
        &QueryRowsInput {
            statement: statement.into(),
            parameters: vec![],
        },
    )
    else {
        panic!("query did not complete");
    };
    assert_eq!(branch, "completed", "{failure:?}");
    value.rows[0]["value"].clone()
}

fn table_name() -> String {
    use std::{
        sync::atomic::{AtomicU32, Ordering},
        time::{SystemTime, UNIX_EPOCH},
    };
    static NEXT_TABLE: AtomicU32 = AtomicU32::new(0);
    format!(
        "rust_ledger_{}_{}",
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos(),
        NEXT_TABLE.fetch_add(1, Ordering::Relaxed)
    )
}

fn call(operation: &str) -> Call<'static> {
    let mut call = Call::new(
        CallId::new(CALL_ID),
        fixture_connection(),
        OperationRef::new("postgresql", operation),
    )
    .unwrap();
    call.idempotency_key = IdempotencyKey::new(CALL_ID);
    call
}

fn fenced_call(attempt: &ReplayStepAttempt) -> Call<'_> {
    let mut call = attempt
        .new_call(
            CallId::new(CALL_ID),
            fixture_connection(),
            OperationRef::new("postgresql", "executeNonIdempotent"),
        )
        .unwrap();
    call.idempotency_key = IdempotencyKey::new(CALL_ID);
    call
}

fn write(
    client: &Arc<Client>,
    input: ExecuteStatementInput,
) -> MutationAttempt<StatementExecution> {
    client.execute_statement().invoke(&call("execute"), &input)
}

fn completed(result: MutationAttempt<StatementExecution>) -> StatementExecution {
    let MutationAttempt::Branch {
        branch,
        value,
        failure,
        ..
    } = result
    else {
        panic!("expected a completed mutation: {result:?}");
    };
    assert_eq!(branch, "completed", "{failure:?}");
    value
}

fn rejected(
    result: MutationAttempt<StatementExecution>,
    branch_id: &str,
    kind: FailureKind,
    sql_state: Option<&str>,
) {
    let MutationAttempt::Branch {
        branch,
        value,
        failure,
        receipt,
    } = result
    else {
        panic!("expected {branch_id}: {result:?}");
    };
    assert_eq!(branch, branch_id, "{failure:?}");
    assert_eq!(failure.unwrap().kind, kind);
    assert_eq!(value, StatementExecution::default());
    assert_eq!(
        receipt.metadata.get("sqlState").map(String::as_str),
        sql_state
    );
}
