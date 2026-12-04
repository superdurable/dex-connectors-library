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
    run_fixture::<F, O>(operation, build, false)
}

#[allow(dead_code)]
pub fn read_capped_fixture<
    F: dex_connectors_sdk::dex_sdk::Flow + 'static,
    O: dex_connectors_sdk::dex_sdk::Value + serde::Serialize,
>(
    operation: &str,
    build: impl Fn(&Arc<Client>) -> Result<F, dex_connectors_sdk::ValidationError>,
) -> Result<(), Box<dyn Error>>
where
    F::StartInput: serde::de::DeserializeOwned,
{
    run_fixture::<F, O>(operation, build, true)
}

fn run_fixture<
    F: dex_connectors_sdk::dex_sdk::Flow + 'static,
    O: dex_connectors_sdk::dex_sdk::Value + serde::Serialize,
>(
    operation: &str,
    build: impl Fn(&Arc<Client>) -> Result<F, dex_connectors_sdk::ValidationError>,
    should_exhaust_cap: bool,
) -> Result<(), Box<dyn Error>>
where
    F::StartInput: serde::de::DeserializeOwned,
{
    let fixture: Value = serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
    let rows = fixture["scenarios"].as_array().unwrap();
    let update = format!("{operation}-workerUpdate");
    let success = format!("{operation}-success");
    let recovery = format!("{operation}-recover-after-lookup-outage");
    let paginated = format!("{operation}-restart-paginated-lookup");
    let recovery_row = rows
        .iter()
        .find(|row| !should_exhaust_cap && row["name"] == paginated)
        .or_else(|| {
            rows.iter()
                .find(|row| !should_exhaust_cap && row["name"] == recovery)
        });
    let row = recovery_row
        .or_else(|| rows.iter().find(|row| row["name"] == update))
        .or_else(|| rows.iter().find(|row| row["name"] == success))
        .unwrap();
    let input = serde_json::from_value(row["input"].clone())?;
    let exchanges: Vec<(u16, Value)> = if recovery_row.is_some() {
        row["exchanges"]
            .as_array()
            .unwrap()
            .iter()
            .map(|exchange| {
                (
                    exchange["status"].as_u64().unwrap().try_into().unwrap(),
                    exchange.clone(),
                )
            })
            .collect()
    } else {
        let statuses: &[u16] = if should_exhaust_cap {
            &[503, 500, 500]
        } else {
            &[503, 200]
        };
        statuses
            .iter()
            .map(|&status| (status, row["exchanges"][0].clone()))
            .collect()
    };
    let server = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
    let mut settings = tempfile::NamedTempFile::new()?;
    let project = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"resend","provider":"resend","connectionName":"resend","modulePath":"github.com/superdurable/dex-connectors-library/connectors/resend/go",
        "configuration":{"baseUrl":format!("http://{}",server.server_addr())},"credentials":{"api_key":"test-secret-token"}
    }]});
    settings.write_all(&serde_json::to_vec(&project)?)?;
    let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
    let client = Arc::new(Client::from_project(&project, "resend")?);
    let (finished, completion) = std::sync::mpsc::channel::<()>();
    let provider = std::thread::spawn(move || {
        let mut first_key = None;
        for (status, exchange) in exchanges {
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
        let mut additional_requests = 0;
        while matches!(
            completion.try_recv(),
            Err(std::sync::mpsc::TryRecvError::Empty)
        ) {
            if let Some(request) = server.recv_timeout(Duration::from_millis(50)).unwrap() {
                additional_requests += 1;
                request.respond(Response::empty(500)).unwrap();
            }
        }
        assert_eq!(additional_requests, 0, "Dex sent an extra provider request");
    });
    let output = super::read_once::<F, O>(|| build(&client), input);
    drop(finished);
    provider.join().expect("provider checks");
    if should_exhaust_cap {
        let error = output
            .err()
            .expect("an unwired uncertain branch must fail the Flow")
            .to_string();
        assert!(
            error.contains("Failed") && error.contains("uncertain"),
            "{error}"
        );
    } else {
        assert_eq!(json!(output?), row["expected"]["output"]);
    }
    Ok(())
}
