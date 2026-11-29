// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_resend::Client;
use serde_json::{Value, json};
use std::error::Error;
use std::io::Write;
use std::sync::Arc;
use std::time::Duration;
use tiny_http::{Response, Server};

pub fn read_fixture<
    F: dex_connectors_sdk::dex_sdk::Flow + 'static,
    O: dex_connectors_sdk::dex_sdk::Value + serde::Serialize,
>(
    operation: &str,
    build: impl Fn(&Arc<Client>) -> Result<F, dex_connectors_sdk::ValidationError>,
) -> Result<(), Box<dyn Error>>
where
    F::StartInput: serde::de::DeserializeOwned,
{
    let fixture: Value = serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
    let rows = fixture["scenarios"].as_array().unwrap();
    let update = format!("{operation}-workerUpdate");
    let success = format!("{operation}-success");
    let row = rows
        .iter()
        .find(|row| row["name"] == update)
        .or_else(|| rows.iter().find(|row| row["name"] == success))
        .unwrap();
    let input = serde_json::from_value(row["input"].clone())?;
    let exchange = row["exchanges"][0].clone();
    let server = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
    let mut settings = tempfile::NamedTempFile::new()?;
    let project = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"resend","provider":"resend","connectionName":"resend","modulePath":"github.com/superdurable/dex-connectors-library/connectors/resend/go",
        "configuration":{"baseUrl":format!("http://{}",server.server_addr())},"credentials":{"api_key":"test-secret-token"}
    }]});
    settings.write_all(&serde_json::to_vec(&project)?)?;
    let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
    let client = Arc::new(Client::from_project(&project, "resend")?);
    let provider = std::thread::spawn(move || {
        let mut first_key = None;
        for status in [503, 200] {
            let mut request = server
                .recv_timeout(Duration::from_secs(30))
                .unwrap()
                .expect("Dex request");
            assert_eq!(
                request.method().as_str(),
                exchange["method"].as_str().unwrap()
            );
            let (path, query) = request.url().split_once('?').unwrap_or((request.url(), ""));
            assert_eq!(
                percent_encoding::percent_decode_str(path)
                    .decode_utf8()
                    .unwrap(),
                exchange["path"].as_str().unwrap()
            );
            let mut params = std::collections::BTreeMap::<String, Vec<String>>::new();
            for (key, value) in form_urlencoded::parse(query.as_bytes()) {
                params
                    .entry(key.into_owned())
                    .or_default()
                    .push(value.into_owned());
            }
            assert_eq!(
                json!(params),
                exchange.get("query").cloned().unwrap_or(json!({}))
            );
            if let Some(expected) = exchange.get("requestBody") {
                let actual: Value =
                    serde_json::from_reader(request.as_reader()).expect("recorded JSON request");
                assert_eq!(&actual, expected);
            }
            for (key, expected) in exchange["requestHeaders"].as_object().unwrap() {
                let sent = request
                    .headers()
                    .iter()
                    .find(|header| header.field.as_str().as_str().eq_ignore_ascii_case(key))
                    .unwrap();
                assert_eq!(sent.value.as_str(), expected[0].as_str().unwrap());
            }
            let key = request
                .headers()
                .iter()
                .find(|header| header.field.equiv("Idempotency-Key"))
                .map(|header| header.value.as_str());
            if exchange["keyMode"] == "derived" {
                let key = key.expect("keyed delivery");
                assert!(!key.is_empty() && key.len() <= 256);
                assert_eq!(first_key.get_or_insert_with(|| key.to_owned()), key);
            } else {
                assert!(key.is_none());
            }
            request
                .respond(
                    Response::from_string(exchange["body"].as_str().unwrap())
                        .with_status_code(status),
                )
                .unwrap();
        }
    });
    let output = super::read_once::<F, O>(|| build(&client), input);
    provider.join().expect("provider checks");
    assert_eq!(json!(output?), row["expected"]["output"]);
    Ok(())
}
