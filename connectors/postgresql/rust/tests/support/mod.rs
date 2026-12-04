// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_postgresql::{Client, Config, Credentials, SslMode};
use dex_connectors_sdk::{ConnectionRef, SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

mod commit_disconnect;

pub use commit_disconnect::CommitDisconnect;

pub fn fixture_connection() -> ConnectionRef {
    ConnectionRef::new("postgresql", "postgresql")
}

pub fn fixture_config() -> (Config, String) {
    let setting = |name| std::env::var(format!("POSTGRESQL_CONNECTOR_TEST_{name}")).unwrap();
    (
        Config {
            host: setting("HOST"),
            port: setting("PORT").parse().unwrap(),
            database: setting("DATABASE"),
            user: setting("USER"),
            ssl_mode: match setting("SSL_MODE").as_str() {
                "disable" => SslMode::Disable,
                "require" => SslMode::Require,
                "verify-ca" => SslMode::VerifyCa,
                "verify-full" => SslMode::VerifyFull,
                _ => panic!("invalid test TLS mode"),
            },
            max_response_bytes: 1024,
            ..Config::default()
        },
        setting("PASSWORD"),
    )
}

pub fn fixture_client(config: Config, password: &str) -> Arc<Client> {
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        fixture_connection(),
        Credentials {
            password: SecretString::new(password),
        },
    )]));
    Arc::new(Client::new(config, Arc::new(credentials)).unwrap())
}
