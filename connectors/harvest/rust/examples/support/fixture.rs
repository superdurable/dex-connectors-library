// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_harvest::Client;
use dex_connectors_sdk::{ValidationError, dex_sdk::Flow, projectconfig::*};
use serde_json::{Value, json};
use std::{error::Error, sync::Arc, time::Duration};

/// Run a consuming Flow against Dex with the recorded provider exchange after one retry.
pub fn verify<F: Flow + 'static, O: dex_connectors_sdk::dex_sdk::Value>(
    operation: &str,
    make_flow: impl Fn(&Arc<Client>) -> Result<F, ValidationError>,
) -> Result<(), Box<dyn Error>> {
    let name = if operation == "getClient"
        || operation.starts_with("delete")
        || (operation.starts_with("update") && operation != "updateCompany")
    {
        format!("{operation}-wide-id")
    } else if operation == "stopTimeEntry" {
        "stopTimeEntry-reconcile-after-unknown".to_owned()
    } else {
        format!("{operation}-success")
    };
    verify_case::<F, O>(&name, make_flow)
}

pub fn verify_case<F: Flow + 'static, O: dex_connectors_sdk::dex_sdk::Value>(
    name: &str,
    make_flow: impl Fn(&Arc<Client>) -> Result<F, ValidationError>,
) -> Result<(), Box<dyn Error>> {
    let doc: Value = serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
    let case = doc["scenarios"]
        .as_array()
        .unwrap()
        .iter()
        .find(|c| c["name"] == name)
        .unwrap();
    let exchanges = case["exchanges"].as_array().unwrap().clone();
    let timer = case["operation"] == "stopTimeEntry";
    let server = tiny_http::Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
    let base_url = format!("http://{}/v2", server.server_addr());
    let provider = std::thread::spawn(move || {
        let count = if timer { exchanges.len() } else { 2 };
        for index in 0..count {
            let exchange = &exchanges[if timer { index } else { 0 }];
            let (status, body) = if timer {
                (
                    exchange["status"].as_u64().unwrap() as u16,
                    exchange["body"].as_str().unwrap(),
                )
            } else if exchange["method"] == "DELETE" {
                if index == 0 {
                    (500, "{}")
                } else {
                    (404, r#"{"error":"missing"}"#)
                }
            } else if index == 0 {
                (
                    if exchange["method"] == "POST" {
                        500
                    } else {
                        503
                    },
                    "",
                )
            } else {
                (
                    exchange["status"].as_u64().unwrap() as u16,
                    exchange["body"].as_str().unwrap(),
                )
            };
            let mut request = server
                .recv_timeout(Duration::from_secs(30))
                .unwrap()
                .expect("missing Harvest request");
            let (path, query) = request.url().split_once('?').unwrap_or((request.url(), ""));
            assert_eq!(
                request.method().as_str(),
                exchange["method"].as_str().unwrap()
            );
            assert_eq!(path, format!("/v2{}", exchange["path"].as_str().unwrap()));
            let params: std::collections::BTreeMap<_, _> = form_urlencoded::parse(query.as_bytes())
                .into_owned()
                .collect();
            let expected: std::collections::BTreeMap<_, _> = exchange["query"]
                .as_object()
                .into_iter()
                .flatten()
                .map(|(k, v)| (k.clone(), v[0].as_str().unwrap().to_owned()))
                .collect();
            assert_eq!(params, expected);
            for (key, vals) in exchange["requestHeaders"].as_object().unwrap() {
                assert!(
                    request.headers().iter().any(|h| h
                        .field
                        .as_str()
                        .as_str()
                        .eq_ignore_ascii_case(key)
                        && h.value.as_str() == vals[0].as_str().unwrap())
                );
            }
            if exchange.get("requestBody").is_some() {
                let actual: Value = serde_json::from_reader(request.as_reader()).unwrap();
                let expected = &exchange["requestBody"];
                assert_request_body("", &actual, expected);
            }
            if exchange.get("requestBody").is_none() {
                assert!(
                    request
                        .headers()
                        .iter()
                        .all(|header| !header.field.equiv("Content-Type"))
                );
                let mut bytes = Vec::new();
                request.as_reader().read_to_end(&mut bytes).unwrap();
                assert!(bytes.is_empty());
            }
            request
                .respond(tiny_http::Response::from_string(body).with_status_code(status))
                .unwrap();
        }
    });
    let client = project_client(base_url)?;
    let result: Value = super::read_once(
        || make_flow(&client),
        serde_json::from_value(case["input"].clone())?,
    )?;
    provider.join().expect("Harvest test provider");
    let expected: O = serde_json::from_value(case["expected"]["output"].clone())?;
    assert_eq!(result, serde_json::to_value(expected)?);
    Ok(())
}
fn assert_request_body(field: &str, actual: &Value, expected: &Value) {
    match expected {
        Value::Object(fields) => {
            let values = actual.as_object().unwrap();
            assert_eq!(values.len(), fields.len());
            for (key, value) in fields {
                assert_request_body(key, &values[key], value);
            }
        }
        Value::Array(items) => {
            let values = actual.as_array().unwrap();
            assert_eq!(values.len(), items.len());
            for (value, item) in values.iter().zip(items) {
                assert_request_body(field, value, item);
            }
        }
        Value::Number(_)
            if matches!(
                field,
                "default_hourly_rate" | "hours" | "total_cost" | "unit_price" | "quantity"
            ) =>
        {
            assert_eq!(actual.as_f64(), expected.as_f64())
        }
        _ => assert_eq!(actual, expected),
    }
}

fn project_client(base_url: String) -> Result<Arc<Client>, Box<dyn Error>> {
    let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
    let scope = Scope::new("harvest-records", "preview");
    let connections = ConnectionStore::new(objects.clone(), scope.clone());
    connections.replace_credential(
        &ConnectionKey::new("harvest", "harvest"),
        0,
        &CredentialMaterial {
            credentials: serde_json::from_value(json!({"api_key": "test-secret-key"}))?,
            expires_at: None,
            auth_method: "api_key".into(),
        },
    )?;
    let settings = serde_json::from_value(
        json!({"baseUrl":base_url,"accountId":"123","timeout":0,"maxResponseBytes":0}),
    )?;
    let entry = ConnectionConfiguration::new(
        "harvest",
        "harvest",
        "github.com/superdurable/dex-connectors-library/connectors/harvest/go",
        "harvest",
        settings,
    );
    let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
    let (written, _) = configurations
        .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
    let snapshot = configurations.freeze_configuration(written.revision)?;
    let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
    Ok(Arc::new(Client::from_project(&project, "harvest")?))
}
