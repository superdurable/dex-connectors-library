// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mysql::{Client, Config, Credentials, QueryRowsInput, RowSet, SslMode};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, OperationRef, Query, QueryAttempt, SecretString,
    StaticCredentialProvider,
};
use serde_json::{Value, json};
use std::{collections::HashMap, sync::Arc, time::Duration};

fn query(client: &Arc<Client>, statement: &str, parameters: Vec<Value>) -> QueryAttempt<RowSet> {
    let call = Call::new(
        CallId::new("af127242-4a7a-4f18-8733-9bfa765d6670"),
        ConnectionRef::new("mysql", "mysql"),
        OperationRef::new("mysql", "query"),
    )
    .unwrap();
    client.query_rows().invoke(
        &call,
        &QueryRowsInput {
            statement: statement.into(),
            parameters,
        },
    )
}

fn client(config: Config, password: &str) -> Arc<Client> {
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        ConnectionRef::new("mysql", "mysql"),
        Credentials {
            password: SecretString::new(password),
        },
    )]));
    Arc::new(Client::new(config, Arc::new(credentials)).unwrap())
}

fn closed_port_config() -> Config {
    let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
    Config {
        host: "127.0.0.1".into(),
        port: listener.local_addr().unwrap().port(),
        database: "connector_test".into(),
        user: "fixture".into(),
        ssl_mode: SslMode::Disable,
        ..Config::default()
    }
}

#[test]
fn rejects_invalid_statements_and_credentials_before_connecting() {
    let database = client(closed_port_config(), "fixture-pass");
    for sql in [
        "",
        "CREATE TABLE example (id INT)",
        "/*! SELECT 1 */",
        "/*M! SELECT 1 */",
        "# comment\nINSERT INTO example VALUES (1)",
        "SELECT '\0'",
    ] {
        assert_branch(
            query(&database, sql, vec![]),
            "defect",
            Some(FailureKind::Validation),
        );
    }
    assert_branch(
        query(&client(closed_port_config(), ""), "SELECT 1", vec![]),
        "defect",
        Some(FailureKind::Authentication),
    );
    let config = Config {
        host: "db.example.test".into(),
        ..closed_port_config()
    };
    let credentials = Arc::new(StaticCredentialProvider::<Credentials>::new(HashMap::new()));
    assert!(Client::new(config, credentials.clone()).is_err());
    let config = Config {
        host: "/tmp/mysql.sock".into(),
        ssl_mode: SslMode::Require,
        ..closed_port_config()
    };
    assert!(Client::new(config, credentials).is_err());
}

#[test]
fn retries_an_unreachable_server_without_provider_details() {
    let database = client(closed_port_config(), "fixture-private");
    let result = query(&database, "SELECT 1", vec![]);
    assert!(matches!(result, QueryAttempt::Retry { failure, .. }
        if failure.kind == FailureKind::Availability && !failure.message.contains("fixture-private")));
}

#[test]
#[ignore = "requires a native MySQL or MariaDB server configured with MYSQL_CONNECTOR_TEST_*"]
fn preserves_prepared_values_and_applies_row_and_byte_limits() {
    let database = client(fixture_config(), &setting("PASSWORD"));
    let rows = assert_branch(
        query(
            &database,
            "SELECT ? AS message, CAST(18446744073709551615 AS UNSIGNED) AS large_value, \
          CAST(? AS DECIMAL(12,3)) AS exact, ? AS absent, \
          UNHEX('00FF') AS binary_value, CAST('2026-12-01 04:05:00.120000' AS DATETIME(6)) AS moment",
            vec![json!("quote '; -- and ?"), json!("17.300"), Value::Null],
        ),
        "completed",
        None,
    );
    assert_eq!(
        json!(rows.rows),
        json!([{
            "message":"quote '; -- and ?", "large_value":"18446744073709551615", "exact":"17.300",
            "absent":null, "binary_value":"AP8=", "moment":"2026-12-01T04:05:00.12"
        }])
    );
    assert_eq!(rows.columns[1].type_name, "UNSIGNED BIGINT");
    assert_eq!(rows.columns[2].type_name, "DECIMAL");
    let empty = assert_branch(
        query(&database, "SELECT 1 AS n WHERE FALSE", vec![]),
        "completed",
        None,
    );
    assert!(empty.rows.is_empty());
    assert_eq!(empty.columns[0].name, "n");

    let limited = assert_branch(
        query(
            &database,
            "SELECT 1 AS n UNION ALL SELECT 2 UNION ALL SELECT 3",
            vec![],
        ),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
    );
    assert!(limited.truncated);
    assert_eq!(limited.rows.len(), 2);
    let bytes = assert_branch(
        query(
            &database,
            "SELECT 'fits' AS result_text UNION ALL SELECT REPEAT('a', 70000)",
            vec![],
        ),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
    );
    assert_eq!(json!(bytes.rows), json!([{"result_text":"fits"}]));
}

#[test]
#[ignore = "requires a native MySQL or MariaDB server configured with MYSQL_CONNECTOR_TEST_*"]
fn classifies_native_refusals_and_pins_read_only_session() {
    let database = client(fixture_config(), &setting("PASSWORD"));
    assert_branch(
        query(&database, "SELECT 1 AS same, 2 AS same", vec![]),
        "defect",
        Some(FailureKind::Validation),
    );
    assert_branch(
        query(&database, "SELECT ?", vec![]),
        "defect",
        Some(FailureKind::Validation),
    );
    assert_branch(
        query(
            &database,
            "SELECT * FROM fixed_missing_rust_connector_table",
            vec![],
        ),
        "providerRejected",
        Some(FailureKind::NotFound),
    );
    assert_branch(
        query(&database, "SELECT 1; SELECT 2", vec![]),
        "providerRejected",
        Some(FailureKind::Validation),
    );
    let denied = client(fixture_config(), "wrong-fixture-password");
    assert_branch(
        query(&denied, "SELECT 1", vec![]),
        "providerRejected",
        Some(FailureKind::Authentication),
    );
    let state = assert_branch(
        query(
            &database,
            "SELECT @@session.time_zone AS zone, CAST(@@session.lock_wait_timeout AS CHAR) AS wait_seconds",
            vec![],
        ),
        "completed",
        None,
    );
    assert_eq!(state.rows[0]["zone"], "+00:00");
    assert_eq!(state.rows[0]["wait_seconds"], "1");
    assert_branch(
        query(
            &database,
            "SELECT SLEEP(2) AS slept FROM (SELECT 1 AS n UNION ALL SELECT 2) AS two_rows",
            vec![],
        ),
        "providerRejected",
        Some(FailureKind::Availability),
    );
}

fn fixture_config() -> Config {
    Config {
        host: setting("HOST"),
        port: setting("PORT").parse().unwrap(),
        database: setting("DATABASE"),
        user: setting("USER"),
        ssl_mode: match setting("SSL_MODE").as_str() {
            "disabled" => SslMode::Disable,
            "required" => SslMode::Require,
            "verify-ca" => SslMode::VerifyCa,
            "verify-identity" => SslMode::VerifyIdentity,
            _ => panic!("invalid test TLS mode"),
        },
        max_rows: 2,
        max_response_bytes: 1024,
        statement_timeout: Duration::from_millis(250),
        ..Config::default()
    }
}

fn setting(name: &str) -> String {
    std::env::var(format!("MYSQL_CONNECTOR_TEST_{name}")).unwrap()
}

fn assert_branch(
    attempt: QueryAttempt<RowSet>,
    expected: &str,
    kind: Option<FailureKind>,
) -> RowSet {
    let QueryAttempt::Branch {
        branch,
        value: output,
        failure,
        receipt,
    } = attempt
    else {
        panic!("expected {expected} but got {attempt:?}");
    };
    assert_eq!(branch, expected, "{failure:?}");
    assert_eq!(failure.as_ref().map(|detail| detail.kind), kind);
    if matches!(expected, "completed" | "truncated") {
        assert!(receipt.metadata.contains_key("connectionId"));
        assert!(receipt.metadata.contains_key("serverVersion"));
    }
    output
}
