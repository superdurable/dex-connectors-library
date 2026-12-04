// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_postgresql::{Client, Config, Credentials, QueryRowsInput, RowSet, SslMode};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, OperationRef, Query, QueryAttempt, SecretString,
    StaticCredentialProvider,
};
use serde_json::{Value, json};
use std::{collections::HashMap, sync::Arc, time::Duration};

fn call() -> Call<'static> {
    Call::new(
        CallId::new("af127242-4a7a-4f18-8733-9bfa765d6670"),
        ConnectionRef::new("postgresql", "postgresql"),
        OperationRef::new("postgresql", "query"),
    )
    .unwrap()
}

fn client(config: Config, password: &str) -> Arc<Client> {
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        call().connection,
        Credentials {
            password: SecretString::new(password),
        },
    )]));
    Arc::new(Client::new(config, Arc::new(credentials)).unwrap())
}

fn query(client: &Arc<Client>, statement: &str, parameters: Vec<Value>) -> QueryAttempt<RowSet> {
    client.query_rows().invoke(
        &call(),
        &QueryRowsInput {
            statement: statement.into(),
            parameters,
        },
    )
}

fn closed_port_config() -> Config {
    let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
    Config {
        host: "127.0.0.1".into(),
        port: listener.local_addr().unwrap().port(),
        database: "connector_test".into(),
        user: "postgres".into(),
        ssl_mode: SslMode::Disable,
        ..Config::default()
    }
}

#[test]
fn rejects_connector_owned_sql_and_invalid_parameters_before_connecting() {
    let client = client(closed_port_config(), "unneeded-password");
    for statement in [
        "",
        "-- start\n/** outer /* inner */ */ CoMmIt",
        "-- comment\rcommit",
        ";; /* lead */ rollback",
        "copy t to stdout",
        "select '\0'",
    ] {
        assert_branch(
            query(&client, statement, vec![]),
            "defect",
            Some(FailureKind::Validation),
            None,
        );
    }
    assert_branch(
        query(&client, "select $1::text", vec![json!("bad\0value")]),
        "defect",
        Some(FailureKind::Validation),
        None,
    );
    assert_branch(
        query(&self::client(closed_port_config(), ""), "select 1", vec![]),
        "defect",
        Some(FailureKind::Authentication),
        None,
    );
}

#[test]
fn retries_an_unreachable_server() {
    let client = client(closed_port_config(), "unneeded-password");
    let result = query(&client, "select 1", vec![]);
    assert!(matches!(result, QueryAttempt::Retry { failure, .. }
        if failure.kind == FailureKind::Availability));
}

#[test]
#[ignore = "requires a real PostgreSQL server configured with POSTGRESQL_CONNECTOR_TEST_*"]
fn queries_and_classifies_native_postgresql_results() {
    let config = || Config {
        host: variable("HOST"),
        port: variable("PORT").parse().unwrap(),
        database: variable("DATABASE"),
        user: variable("USER"),
        ssl_mode: match variable("SSL_MODE").as_str() {
            "disable" => SslMode::Disable,
            "require" => SslMode::Require,
            "verify-ca" => SslMode::VerifyCa,
            "verify-full" => SslMode::VerifyFull,
            _ => panic!("invalid test TLS mode"),
        },
        max_rows: 2,
        max_response_bytes: 1024,
        statement_timeout: Duration::from_millis(100),
        ..Config::default()
    };
    let password = variable("PASSWORD");
    let database = client(config(), &password);
    let returned = assert_branch(
        query(
            &database,
            "select $1::text as label, $2::int8 as large, $3::numeric as exact, $4::jsonb as doc, \
             $5::int as unknown, $6::bytea as bytes, $7::bool as enabled, \
             '2026-11-30 12:00:00.12+00'::timestamptz as applied, array[1,2] as ids",
            vec![
                json!("O'Reilly; --"),
                json!("9007199254740993"),
                json!("120.300"),
                json!({"number": 9007199254740993_i64}),
                Value::Null,
                json!(r"\x00ff"),
                json!(true),
            ],
        ),
        "completed",
        None,
        None,
    );
    assert_eq!(
        returned
            .columns
            .iter()
            .map(|column| column.type_oid)
            .collect::<Vec<_>>(),
        [25, 20, 1700, 3802, 23, 17, 16, 1184, 1007]
    );
    assert_eq!(returned.columns.last().unwrap().type_name, "");
    assert_eq!(
        json!(returned.rows),
        json!([{
            "label": "O'Reilly; --", "large": "9007199254740993", "exact": "120.300",
            "doc": {"number": 9007199254740993_i64}, "unknown": null, "bytes": "AP8=",
            "enabled": true, "applied": "2026-11-30T12:00:00.12Z", "ids": "{1,2}"
        }])
    );

    let empty = assert_branch(
        query(&database, "select 1 as item where false", vec![]),
        "completed",
        None,
        None,
    );
    assert!(empty.rows.is_empty());
    assert_eq!(empty.columns[0].type_name, "int4");

    let truncated = assert_branch(
        query(&database, "select generate_series(1,3) as item", vec![]),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
        None,
    );
    assert!(truncated.truncated);
    assert_eq!(json!(truncated.rows), json!([{"item":1},{"item":2}]));

    let truncated = assert_branch(
        query(&database, "select repeat('ä',3000) as item", vec![]),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
        None,
    );
    assert!(truncated.truncated && truncated.rows.is_empty());

    for (sql, kind, state) in [
        (
            "select * from dex_missing_table",
            FailureKind::NotFound,
            "42P01",
        ),
        ("select 1; select 2", FailureKind::Validation, "42601"),
        (
            "create table dex_read_only_guard (id int)",
            FailureKind::Authorization,
            "25006",
        ),
        ("select pg_sleep(1)", FailureKind::Availability, "57014"),
    ] {
        assert_branch(
            query(&database, sql, vec![]),
            "providerRejected",
            Some(kind),
            Some(state),
        );
    }

    for sql in ["select $1::text", "select 1 as duplicate, 2 as duplicate"] {
        assert_branch(
            query(&database, sql, vec![]),
            "defect",
            Some(FailureKind::Validation),
            None,
        );
    }

    let result = query(
        &database,
        "do $$ begin raise sqlstate '40001'; end $$",
        vec![],
    );
    assert!(
        matches!(result, QueryAttempt::Retry { failure, .. } if failure.kind == FailureKind::Conflict)
    );
    let encryption = assert_branch(
        query(
            &database,
            "select ssl from pg_stat_ssl where pid = pg_backend_pid()",
            vec![],
        ),
        "completed",
        None,
        None,
    );
    assert_eq!(encryption.rows[0]["ssl"], variable("SSL_MODE") != "disable");
    let invalid_password = client(config(), &format!("{password}-wrong"));
    assert_branch(
        query(&invalid_password, "select 1", vec![]),
        "providerRejected",
        Some(FailureKind::Authentication),
        Some("28P01"),
    );
}

fn variable(suffix: &str) -> String {
    std::env::var(format!("POSTGRESQL_CONNECTOR_TEST_{suffix}")).unwrap()
}

fn assert_branch(
    attempt: QueryAttempt<RowSet>,
    expected: &str,
    kind: Option<FailureKind>,
    sql_state: Option<&str>,
) -> RowSet {
    let QueryAttempt::Branch {
        branch,
        value,
        receipt,
        failure,
    } = attempt
    else {
        panic!("expected {expected}, got {attempt:?}");
    };
    assert_eq!(branch, expected, "{failure:?}");
    assert_eq!(failure.as_ref().map(|failure| failure.kind), kind);
    assert_eq!(
        receipt.metadata.get("sqlState").map(String::as_str),
        sql_state
    );
    if matches!(expected, "completed" | "truncated") {
        assert!(receipt.metadata.contains_key("backendPid"));
        assert!(receipt.metadata.contains_key("serverVersion"));
    }
    value
}
