// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_lianlianpay::{Client, QueryPaymentStatusInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_lianlianpay::Credentials;
}
const ORIGIN: &str = "https://openapi.lianlianpay.com";
const CONNECTOR_ID: &str = "lianlianpay";
const OPERATION_ID: &str = "queryPaymentStatus";
#[path = "support/http_query.rs"]
mod http_query;
#[path = "support/synthetic_key.rs"]
mod synthetic_key;
fn scenario_credentials(name: &str) -> connector::Credentials {
    let mut pem = synthetic_key::pem();
    if name.ends_with("-escaped-order") {
        let key = openssl::pkey::PKey::private_key_from_pem(pem.as_bytes()).unwrap();
        pem = String::from_utf8(key.private_key_to_pem_pkcs8().unwrap()).unwrap();
    }
    connector::Credentials {
        merchant_id: "2020042200284052".into(),
        private_key: dex_connectors_sdk::SecretString::new(pem),
    }
}
#[test]
fn replay_payment_statuses() {
    http_query::replay_at_origin(
        "queryPaymentStatus",
        ORIGIN,
        |name, credentials, http, limit, _| {
            Arc::new(
                Client::with_http_client(
                    ORIGIN,
                    if name == "queryPaymentStatus-oversized" {
                        16
                    } else {
                        limit
                    },
                    credentials,
                    http,
                    || 1767225600000,
                )
                .unwrap(),
            )
            .query_payment_status()
        },
    );
}
