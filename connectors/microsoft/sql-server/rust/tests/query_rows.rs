// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_sql_server::{
    Client, Config, Credentials, Encryption, QueryRowsInput, RowSet,
};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, OperationRef, Query, QueryAttempt, SecretString,
    StaticCredentialProvider,
};
use serde_json::{Value, json};
use std::{collections::HashMap, sync::Arc, time::Duration};
use uuid::Uuid;

const CONNECTION: &str = "microsoft-sql-server";

#[test]
fn validates_sql_and_bindings_before_using_credentials() {
    let database = client(closed_port_config(), "");
    for (sql, bind) in [
        ("", vec![]),
        (
            "/* nested /* comment */ */ SELECT @p0 AS value",
            vec![json!(1)],
        ),
        ("SELECT 1 AS value; COMMIT TRANSACTION", vec![]),
        ("SELECT [unterminated AS value", vec![]),
        ("SELECT @p1 AS value", vec![]),
        ("SELECT @p1 AS value", vec![json!(1), json!(2)]),
        ("SELECT '\0' AS value", vec![]),
    ] {
        branch(
            query(&database, sql, bind),
            "defect",
            Some(FailureKind::Validation),
        );
    }
    branch(
        query(&database, "SELECT N'@p1; COMMIT' AS [commit]", vec![]),
        "defect",
        Some(FailureKind::Authentication),
    );
    let credentials = Arc::new(StaticCredentialProvider::<Credentials>::new(HashMap::new()));
    let remote = Config {
        host: "sql.example.test".into(),
        ..closed_port_config()
    };
    assert!(Client::new(remote, credentials).is_err());
}

#[test]
fn retries_an_unreachable_server_with_a_safe_failure() {
    let database = client(closed_port_config(), "fixture-private");
    let result = query(&database, "SELECT 1 AS n", vec![]);
    assert!(matches!(result, QueryAttempt::Retry { failure, .. }
        if failure.kind == FailureKind::Availability && !failure.message.contains("fixture-private")));
}

#[test]
#[ignore = "requires the encrypted scripted TDS connector fixture"]
fn runs_parameters_and_classifies_tds_responses() {
    let database = fixture();
    let result = query(
        &database,
        "SELECT refund_id, amount_usd FROM dbo.refund_ledger WHERE order_id = @p1",
        vec![json!("sql-server-java-fixture")],
    );
    match &result {
        QueryAttempt::Branch { receipt, .. } => {
            assert!(receipt.metadata.contains_key("processId"));
            assert!(receipt.metadata.contains_key("serverVersion"));
        }
        _ => panic!("expected a result branch"),
    }
    let rows = branch(result, "completed", None);
    assert_eq!(rows.rows[0]["refund_id"], "9007199254740993");
    assert_eq!(rows.rows[0]["amount_usd"], "17.30");
    assert_eq!(rows.columns[0].type_name, "BIGINT");
    assert_eq!(rows.columns[1].type_name, "DECIMAL");
    let rows = branch(
        query(&database, "SELECT 1 AS fixture_rows", vec![]),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
    );
    assert_eq!(rows.rows.len(), 2);
    let rows = branch(
        query(&database, "SELECT 1 AS fixture_large", vec![]),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
    );
    assert_eq!(rows.rows[0]["payload"], "fits");
    let plp = branch(
        query(&database, "SELECT 1 AS fixture_plp", vec![]),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
    );
    assert_eq!(plp.rows.len(), 1);
    assert_eq!(plp.rows[0]["payload"], "cash 💵");
    let exact = branch(
        query(&database, "SELECT 1 AS fixture_exact_types", vec![]),
        "completed",
        None,
    );
    assert_eq!(exact.rows[0]["amount"], "922337203685477.5807");
    assert_eq!(exact.rows[0]["moment"], "2026-12-01T12:01:02.1200001+05:30");
    branch(
        query(&database, "SELECT 1 AS fixture_extra", vec![]),
        "invalidResponse",
        Some(FailureKind::Protocol),
    );
    let missing = query(&database, "SELECT 1 AS fixture_missing", vec![]);
    assert!(
        matches!(&missing, QueryAttempt::Branch { failure: Some(failure), receipt, .. }
        if receipt.metadata.get("errorNumber").is_some_and(|number| number == "208")
        && !failure.message.contains("synthetic provider diagnostic"))
    );
    branch(missing, "providerRejected", Some(FailureKind::NotFound));
    assert!(
        matches!(query(&database, "SELECT 1 AS fixture_deadlock", vec![]),
        QueryAttempt::Retry { failure, .. } if failure.kind == FailureKind::Conflict)
    );
    branch(
        query(&database, "SELECT 1 AS fixture_delay", vec![]),
        "providerRejected",
        Some(FailureKind::Availability),
    );
    let wrong_password = client(fixture_config(), "wrong-fixture-password");
    branch(
        query(&wrong_password, "SELECT 1 AS n", vec![]),
        "providerRejected",
        Some(FailureKind::Authentication),
    );
    if fixture_config().encrypt == Encryption::TrustServerCertificate {
        let verified = client(
            Config {
                encrypt: Encryption::Mandatory,
                ..fixture_config()
            },
            &setting("PASSWORD"),
        );
        branch(
            query(&verified, "SELECT 1 AS fixture_rows", vec![]),
            "providerRejected",
            Some(FailureKind::Authentication),
        );
    }
}

#[test]
#[ignore = "requires a SQL Server service configured with SQLSERVER_CONNECTOR_TEST_*"]
fn decodes_native_values_and_caps_plp_before_reading_the_entire_value() {
    let database = fixture();
    let rows = branch(
        query(
            &database,
            "SELECT @p1 AS label, @p1 AS again, CAST(9007199254740993 AS BIGINT) AS large_value, \
         CAST(17.300 AS DECIMAL(12,3)) AS exact, CAST(922337203685477.5807 AS MONEY) AS amount, \
         CAST(1 AS BIT) AS flag, CAST('2026-12-01 12:01:02.1200001 +05:30' AS DATETIMEOFFSET) AS moment, \
         CAST(0x00FF AS VARBINARY(2)) AS bytes",
            vec![json!("O'Reilly; --")],
        ),
        "completed",
        None,
    );
    let row = &rows.rows[0];
    assert_eq!(row["label"], "O'Reilly; --");
    assert_eq!(row["again"], row["label"]);
    assert_eq!(row["large_value"], "9007199254740993");
    assert_eq!(row["exact"], "17.300");
    assert_eq!(row["amount"], "922337203685477.5807");
    assert_eq!(row["flag"], true);
    assert_eq!(row["moment"], "2026-12-01T12:01:02.1200001+05:30");
    assert_eq!(row["bytes"], "AP8=");
    let rows = branch(
        query(
            &database,
            "SELECT 1 AS n UNION ALL SELECT 2 UNION ALL SELECT 3",
            vec![],
        ),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
    );
    assert_eq!(rows.rows.len(), 2);
    let rows = branch(
        query(
            &database,
            "SELECT REPLICATE(CAST(N'x' AS NVARCHAR(MAX)), 100000) AS payload",
            vec![],
        ),
        "truncated",
        Some(FailureKind::ResponseTooLarge),
    );
    assert!(rows.rows.is_empty());
    branch(
        query(&database, "SELECT 1 AS same, 2 AS same", vec![]),
        "defect",
        Some(FailureKind::Validation),
    );
    branch(
        query(
            &database,
            "SELECT * FROM dbo.fixed_missing_rust_connector_test",
            vec![],
        ),
        "providerRejected",
        Some(FailureKind::NotFound),
    );
}

fn fixture() -> Arc<Client> {
    client(fixture_config(), &setting("PASSWORD"))
}

fn fixture_config() -> Config {
    Config {
        host: setting("HOST"),
        port: setting("PORT").parse().unwrap(),
        database: setting("DATABASE"),
        user: setting("USER"),
        encrypt: Encryption::parse(&setting("ENCRYPT")).unwrap(),
        connect_timeout: Duration::from_secs(3),
        statement_timeout: Duration::from_secs(2),
        max_rows: 2,
        max_response_bytes: 1024,
    }
}

fn setting(name: &str) -> String {
    std::env::var(format!("SQLSERVER_CONNECTOR_TEST_{name}"))
        .expect("SQL Server connector test setting")
}

fn closed_port_config() -> Config {
    let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
    Config {
        host: "127.0.0.1".into(),
        port: listener.local_addr().unwrap().port(),
        database: "fixture".into(),
        user: "fixture".into(),
        encrypt: Encryption::Disable,
        connect_timeout: Duration::from_millis(500),
        ..Config::default()
    }
}

fn client(config: Config, password: &str) -> Arc<Client> {
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        ConnectionRef::new(CONNECTION, CONNECTION),
        Credentials {
            password: SecretString::new(password),
        },
    )]));
    Arc::new(Client::new(config, Arc::new(credentials)).unwrap())
}

fn query(client: &Arc<Client>, sql: &str, parameters: Vec<Value>) -> QueryAttempt<RowSet> {
    let call = Call::new(
        CallId::new(Uuid::new_v4().to_string()),
        ConnectionRef::new(CONNECTION, CONNECTION),
        OperationRef::new(CONNECTION, "query"),
    )
    .unwrap();
    client.query_rows().invoke(
        &call,
        &QueryRowsInput {
            statement: sql.into(),
            parameters,
        },
    )
}

fn branch(result: QueryAttempt<RowSet>, expected: &str, kind: Option<FailureKind>) -> RowSet {
    match result {
        QueryAttempt::Branch {
            branch,
            value,
            failure,
            ..
        } => {
            assert_eq!(branch, expected, "{failure:?}");
            assert_eq!(failure.map(|failure| failure.kind), kind);
            value
        }
        QueryAttempt::Retry { failure, .. } => {
            panic!("expected {expected}, got Retry: {failure:?}")
        }
    }
}
