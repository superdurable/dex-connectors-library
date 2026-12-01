// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_sql_server::{Client, Config, Credentials, Encryption};
use dex_connectors_sdk::{ConnectionRef, SecretString, StaticCredentialProvider};
use std::{collections::HashMap, env, error::Error, sync::Arc};

pub fn client() -> Result<Arc<Client>, Box<dyn Error>> {
    let setting = |name: &str| env::var(format!("SQLSERVER_CONNECTOR_TEST_{name}"));
    let config = Config {
        host: setting("HOST")?,
        port: setting("PORT")?.parse()?,
        database: setting("DATABASE")?,
        user: setting("USER")?,
        encrypt: Encryption::parse(&setting("ENCRYPT")?)?,
        ..Config::default()
    };
    let connection = ConnectionRef::new("microsoft-sql-server", "microsoft-sql-server");
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        connection,
        Credentials {
            password: SecretString::new(setting("PASSWORD")?),
        },
    )]));
    Ok(Arc::new(Client::new(config, Arc::new(credentials))?))
}
