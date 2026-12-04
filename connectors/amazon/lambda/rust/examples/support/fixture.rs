// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_amazon_lambda::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordApi {
    pub scenario: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl RecordApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"amazon-lambda","connectionName":"amazon-lambda","provider":"amazon-lambda",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/amazon/lambda/go",
            "configuration":{"endpoint":format!("http://{}",listener.server_addr()),"timeout":"15s","region":"eu-west-1","maxResponseBytes":0},
            "credentials":{"access_key_id":"AKIALAMBDACONNECTOR","secret_access_key":"lambda-test-secret"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let fixtures: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| {
                s["operation"] == operation
                    && (operation != "deleteFunction" || s["name"] == "deleteFunction-deleted")
                    && matches!(
                        s["expected"]["branch"].as_str(),
                        Some("found" | "listed" | "updated" | "deleted")
                    )
            })
            .unwrap()
            .clone();
        let success = scenario["exchanges"][0].clone();
        let mut unavailable = success.clone();
        unavailable["status"] = json!(503);
        let mut exchanges = vec![unavailable];
        if matches!(operation, "updateFunctionDescription" | "deleteFunction") {
            let mut refused = success.clone();
            refused["status"] = json!(403);
            refused["body"] = json!("{\"message\":\"refused\"}");
            exchanges.push(refused);
        }
        exchanges.push(success);
        let server = thread::spawn(move || {
            for exchange in exchanges {
                let mut request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("Lambda API request");
                assert_eq!(request.method().as_str(), exchange["method"]);
                let signature = request
                    .headers()
                    .iter()
                    .find(|header| header.field.equiv("Authorization"))
                    .expect("signed Lambda request")
                    .value
                    .as_str()
                    .to_owned();
                assert!(signature.starts_with("AWS4-HMAC-SHA256 Credential=AKIALAMBDACONNECTOR/"));
                let signed_headers = if request.method().as_str() == "PUT" {
                    let actual: serde_json::Value =
                        serde_json::from_reader(request.as_reader()).unwrap();
                    assert_eq!(actual, exchange["requestBody"]);
                    "content-length;content-type;host;x-amz-date"
                } else {
                    "host;x-amz-date"
                };
                assert!(signature.contains(&format!(
                    "/eu-west-1/lambda/aws4_request, SignedHeaders={signed_headers}, Signature="
                )));
                let (path, query) = request.url().split_once('?').unwrap_or((request.url(), ""));
                assert_eq!(path, exchange["path"]);
                let mut values = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (k, v) in form_urlencoded::parse(query.as_bytes()) {
                    values
                        .entry(k.into_owned())
                        .or_default()
                        .push(v.into_owned());
                }
                assert_eq!(
                    json!(values),
                    exchange.get("query").cloned().unwrap_or_else(|| json!({}))
                );
                let status = u16::try_from(exchange["status"].as_u64().unwrap()).unwrap();
                request
                    .respond(
                        Response::from_string(exchange["body"].as_str().unwrap_or(""))
                            .with_status_code(StatusCode(status)),
                    )
                    .unwrap();
            }
        });
        Ok(Self {
            scenario,
            settings,
            server,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "amazon-lambda")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Lambda provider assertions");
    }
}
