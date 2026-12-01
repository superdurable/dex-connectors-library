// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tencent_wecom::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct WeComApi {
    pub scenario: serde_json::Value,
    connection_name: &'static str,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl WeComApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let (connection_name, method, credentials) = if operation
            .starts_with("sendApplicationMessage-")
        {
            (
                "wecom-app",
                "application",
                json!({"auth_method":"application","corp_id":"ww1a2b3c4d5e6f7a8b","agent_id":"1000002","corp_secret":"REDACTED_CORP_SECRET"}),
            )
        } else {
            (
                "wecom-robot",
                "group-robot",
                json!({"auth_method":"group-robot","webhook_key":"REDACTED-WEBHOOK-KEY"}),
            )
        };
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"wecom","connectionName":connection_name,"provider":"wecom",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/tencent/wecom/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "authMethodId":method,"credentials":credentials
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let fixtures: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["name"] == operation)
            .unwrap()
            .clone();
        let mut exchanges = scenario["exchanges"].as_array().unwrap().clone();
        if method == "application" {
            let mut rejected = exchanges[1].clone();
            rejected["body"] = json!(r#"{"errcode":42001}"#);
            let mut refreshed = exchanges[0].clone();
            refreshed["body"] =
                json!(r#"{"errcode":0,"access_token":"REDACTED_SECOND_TOKEN","expires_in":7200}"#);
            exchanges[1]["query"]["access_token"][0] = json!("REDACTED_SECOND_TOKEN");
            exchanges.splice(1..1, [rejected, refreshed]);
        } else {
            let mut unavailable = exchanges[0].clone();
            unavailable["status"] = json!(503);
            exchanges.insert(0, unavailable);
        }
        let server = thread::spawn(move || {
            for exchange in exchanges {
                let mut request = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("WeCom API request");
                assert_eq!(request.method().as_str(), exchange["method"]);
                if let Some(expected) = exchange.get("requestBody") {
                    let mut bytes = Vec::new();
                    request.as_reader().read_to_end(&mut bytes).unwrap();
                    assert_eq!(
                        serde_json::from_slice::<serde_json::Value>(&bytes).unwrap(),
                        *expected
                    );
                }
                let mut query = form_urlencoded::Serializer::new(String::new());
                for (name, values) in exchange["query"].as_object().unwrap() {
                    for value in values.as_array().unwrap() {
                        query.append_pair(name, value.as_str().unwrap());
                    }
                }
                assert_eq!(
                    request.url(),
                    format!("{}?{}", exchange["path"].as_str().unwrap(), query.finish())
                );
                let status = u16::try_from(exchange["status"].as_u64().unwrap()).unwrap();
                request
                    .respond(
                        Response::from_string(exchange["body"].as_str().unwrap())
                            .with_status_code(StatusCode(status)),
                    )
                    .unwrap();
            }
        });
        Ok(Self {
            connection_name,
            scenario,
            settings,
            server,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(
            &project,
            self.connection_name,
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("WeCom provider assertions");
    }
}
