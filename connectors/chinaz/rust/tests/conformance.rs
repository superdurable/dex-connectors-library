// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_chinaz::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
pub mod http_query_operations;

#[path = "support/multipart_form.rs"]
mod multipart_form;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay_with_content_check(
        "chinaz",
        "https://fixture.chinaz.com",
        check_request,
        |scenario| {
            assert_eq!(scenario.operation_id, "getSiteTDK");
            let key = if scenario.name == "getSiteTDK-defect" {
                ""
            } else {
                "secretTestKey"
            };
            let limit = if scenario.name == "getSiteTDK-oversized" {
                16
            } else {
                1048576
            };
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                SecretString::new(key),
            )]));
            let client = Arc::new(
                Client::with_http_client(
                    "https://fixture.chinaz.com",
                    limit,
                    Arc::new(credentials),
                    scenario.http.clone(),
                )
                .unwrap(),
            );
            scenario.check(client.get_site_tdk());
        },
    );
}

fn check_request(
    request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
    exchange: &serde_json::Value,
    scenario: &str,
) {
    let mut headers = std::collections::BTreeMap::new();
    for (name, value) in &request.headers {
        let header = if name.eq_ignore_ascii_case("Content-Type") {
            multipart_form::assert_parts(
                value,
                &request.body,
                &exchange["requestBody"]["$multipart"],
            );
            "multipart/form-data"
        } else {
            value
        };
        headers.entry(name).or_insert_with(Vec::new).push(header);
    }
    assert_eq!(
        serde_json::to_value(headers).unwrap(),
        exchange["requestHeaders"],
        "{scenario}"
    );
}

#[test]
fn verifies_binary_multipart_framing() {
    let parts = serde_json::json!([{"headers":{"Content-Disposition":["form-data; name=\"file\""]},"bodyBase64":"AP8="}]);
    let header = b"--test\r\ncontent-disposition: form-data; name=\"file\"\r\n\r\n";
    let ending = b"\r\n--test--\r\n";
    let content_type = "multipart/form-data; boundary=\"test\"";
    let wire = [header.as_slice(), b"\x00\xff", ending].concat();
    multipart_form::assert_parts(content_type, &wire, &parts);
    for damaged in [
        [header.as_slice(), b"ab", ending].concat(),
        [wire.as_slice(), b"extra"].concat(),
        [
            b"--test\r\ncontent-disposition: form-data; name=\"domain\"\r\n\r\n\x00\xff".as_slice(),
            ending,
        ]
        .concat(),
    ] {
        assert!(
            std::panic::catch_unwind(|| multipart_form::assert_parts(
                content_type,
                &damaged,
                &parts
            ))
            .is_err()
        );
    }
}
