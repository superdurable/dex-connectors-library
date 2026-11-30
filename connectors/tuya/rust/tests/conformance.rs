// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tuya::{Client, Config, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("tuya", "https://openapi.tuyacn.com", |scenario| {
        let creds = Credentials {
            client_id: SecretString::new("sample-client-id"),
            client_secret: SecretString::new("sample-client-secret"),
        };
        let provider = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            creds,
        )])));
        let config = Config {
            max_response_bytes: if scenario.name == "getDeviceDetails-oversize" {
                8
            } else {
                1048576
            },
            ..Default::default()
        };
        let seed = scenario.document["randomSeed"]
            .as_str()
            .unwrap_or("")
            .to_owned();
        let draws = std::sync::atomic::AtomicU64::new(0);
        let nonce = Arc::new(move || {
            use sha2::{Digest, Sha256};
            let index = draws.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
            let bytes = Sha256::new()
                .chain_update(seed.as_bytes())
                .chain_update((index / 2).to_be_bytes())
                .finalize();
            let offset = (index % 2) as usize * 16;
            bytes[offset..offset + 16].try_into().ok()
        });
        let client = Arc::new(
            Client::with_http_client(
                config,
                provider,
                scenario.http.clone(),
                || std::time::UNIX_EPOCH + std::time::Duration::from_secs(1767323045),
                nonce,
            )
            .unwrap(),
        );
        assert_eq!(scenario.operation_id, "getDeviceDetails");
        scenario.check(client.get_device_details());
    });
}

#[test]
fn validates_the_destination_and_body_limit_before_requesting_credentials() {
    let provider = Arc::new(StaticCredentialProvider::new(HashMap::new()));
    for endpoint in [
        "https://openapi.tuyaus.com.example.org",
        "https://openapi.tuyaus.com/path",
        "http://openapi.tuyaus.com",
    ] {
        assert!(
            Client::new(
                Config {
                    endpoint: endpoint.into(),
                    ..Config::default()
                },
                provider.clone()
            )
            .is_err()
        );
    }
    for (limit, valid) in [(16 << 20, true), ((16 << 20) + 1, false)] {
        assert_eq!(
            Client::new(
                Config {
                    endpoint: "https://openapi-weaz.tuyaeu.com".into(),
                    max_response_bytes: limit,
                    ..Config::default()
                },
                provider.clone()
            )
            .is_ok(),
            valid
        );
    }
}
