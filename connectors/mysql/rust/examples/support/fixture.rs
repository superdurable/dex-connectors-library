// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mysql::Client;
use dex_connectors_sdk::projectconfig::{
    Configuration, ConfigurationStore, ConnectionConfiguration, ConnectionKey, ConnectionStore,
    CredentialMaterial, InMemoryObjectStore, ObjectStore, Scope, load_project_from_object_store,
};
use mysql_async::{Conn, OptsBuilder, prelude::Queryable};
use serde_json::json;
use std::{
    error::Error,
    sync::Arc,
    time::{Duration, SystemTime, UNIX_EPOCH},
};

pub fn refund_fixture(port_override: Option<u16>) -> Result<(Arc<Client>, String), Box<dyn Error>> {
    let host = setting("HOST")?;
    let port: u16 = setting("PORT")?.parse()?;
    let database = setting("DATABASE")?;
    let user = setting("USER")?;
    let password = setting("PASSWORD")?;
    let ssl_mode = setting("SSL_MODE")?;
    if ssl_mode != "disabled" || !matches!(host.as_str(), "127.0.0.1" | "::1") {
        return Err(
            "The test fixture seeding requires a loopback database with TLS disabled".into(),
        );
    }
    let now = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos();
    let order_id = format!("rust-mysql-verification-{now}");
    let opts = OptsBuilder::default()
        .ip_or_hostname(host.as_str())
        .tcp_port(port)
        .prefer_socket(false)
        .db_name(Some(database.as_str()))
        .user(Some(user.as_str()))
        .pass(Some(password.as_str()));
    tokio::runtime::Builder::new_current_thread().enable_all().build()?.block_on(async {
        let mut conn = Conn::new(opts).await?;
        let schema = include_str!("../../../go/examples/record-refund/schema.sql")
            .lines().filter(|line| !line.trim_start().starts_with("--")).collect::<Vec<_>>().join("\n");
        for statement in schema.split(';').map(str::trim).filter(|sql| !sql.is_empty()) {
            conn.query_drop(statement).await?;
        }
        conn.exec_drop(
            "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?,17.30,UUID())",
            (&order_id,),
        ).await?;
        conn.disconnect().await
    }).map_err(|_| "Could not seed the MySQL refund fixture")?;

    let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
    let scope = Scope::new("mysql-rust-example", "preview");
    let connections = ConnectionStore::new(objects.clone(), scope.clone());
    connections.replace_credential(
        &ConnectionKey::new("mysql", "mysql"),
        0,
        &CredentialMaterial {
            credentials: serde_json::from_value(json!({"password": password}))?,
            expires_at: None,
            auth_method: "apiKey".into(),
        },
    )?;
    let entry = ConnectionConfiguration::new(
        "mysql",
        "mysql",
        "github.com/superdurable/dex-connectors-library/connectors/mysql/go",
        "mysql",
        serde_json::from_value(json!({
            "host": host, "port": port_override.unwrap_or(port), "database": database, "user": user, "sslMode": ssl_mode,
            "statementTimeout": Duration::from_secs(2).as_nanos() as u64,
        }))?,
    );
    let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
    let (written, _) = configurations
        .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
    let snapshot = configurations.freeze_configuration(written.revision)?;
    let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
    Ok((Arc::new(Client::from_project(&project, "mysql")?), order_id))
}

fn setting(name: &str) -> Result<String, std::env::VarError> {
    std::env::var(format!("MYSQL_CONNECTOR_TEST_{name}"))
}
