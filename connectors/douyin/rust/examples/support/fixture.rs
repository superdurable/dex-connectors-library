// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_douyin::Client;
use dex_connectors_sdk::{
    projectconfig::*,
    providerhttp::{AddressPolicy, ProviderHttpClient},
};
use std::{error::Error, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub input: serde_json::Value,
    pub expected: serde_json::Value,
    origin: String,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let origin = format!("http://{}", listener.server_addr());
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-int64-counts");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let offset = chrono::FixedOffset::east_opt(8 * 3600).unwrap();
        let date = chrono::Utc::now().with_timezone(&offset).date_naive() - chrono::Days::new(2);
        let start = date
            .and_hms_opt(0, 0, 0)
            .unwrap()
            .and_local_timezone(offset)
            .unwrap()
            .timestamp();
        let input = serde_json::json!({"date":date.to_string()});
        let expected = scenario["expected"]["output"].clone();
        let body = scenario["exchanges"][1]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let server = thread::spawn(move || {
            for attempt in 1..=5 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                let (status, response) = if attempt == 1 || attempt == 3 {
                    assert_eq!(req.method(), &tiny_http::Method::Post);
                    assert_eq!(req.url(), "/oauth/client_token/");
                    let value: serde_json::Value =
                        serde_json::from_reader(req.as_reader()).unwrap();
                    assert_eq!(
                        value,
                        serde_json::json!({"grant_type":"client_credential","client_key":"tt-test-app","client_secret":"test-client-secret"})
                    );
                    (200,serde_json::json!({"data":{"error_code":0,"expires_in":7200,"access_token":if attempt==1{"old-token"}else{"fresh-token"}}}).to_string())
                } else {
                    assert_eq!(req.method(), &tiny_http::Method::Get);
                    assert_eq!(
                        req.url(),
                        format!(
                            "/api/platform/v2/data_analysis/query_behavior_data/?end_time={}&start_time={start}",
                            start + 86399
                        )
                    );
                    let token = req
                        .headers()
                        .iter()
                        .find(|header| header.field.equiv("Access-Token"))
                        .unwrap()
                        .value
                        .as_str();
                    assert_eq!(
                        token,
                        if attempt == 2 {
                            "old-token"
                        } else {
                            "fresh-token"
                        }
                    );
                    match attempt {
                        2 => (200, r#"{"err_no":28001008}"#.into()),
                        4 => (503, String::new()),
                        _ => (200, body.clone()),
                    }
                };
                req.respond(Response::from_string(response).with_status_code(StatusCode(status)))
                    .unwrap();
            }
        });
        Ok(Self {
            origin,
            server,
            expected,
            input,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("douyin-analytics", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("douyin", "douyin"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    serde_json::json!({"clientKey": "tt-test-app", "clientSecret": "test-client-secret"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings =
            serde_json::from_value(serde_json::json!({"timeout":0, "maxResponseBytes":0}))?;
        let entry = ConnectionConfiguration::new(
            "douyin",
            "douyin",
            "github.com/superdurable/dex-connectors-library/connectors/douyin/go",
            "douyin",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "douyin",
            Arc::new(LoopbackProvider {
                origin: self.origin.clone(),
                http: ProviderHttpClient::new(
                    Duration::from_secs(10),
                    AddressPolicy::PrivateNetworkHttp,
                )?,
            }),
        )?))
    }
    pub fn verify(self) {
        self.server.join().expect("Douyin provider assertions");
    }
}

struct LoopbackProvider {
    origin: String,
    http: ProviderHttpClient,
}
impl dex_connectors_sdk::providerhttp::ProviderHttpTransport for LoopbackProvider {
    fn send(
        &self,
        request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<
        dex_connectors_sdk::providerhttp::ProviderHttpResponse,
        dex_connectors_sdk::providerhttp::ProviderHttpError,
    > {
        let path = request
            .url
            .strip_prefix("https://open.douyin.com/")
            .expect("official origin");
        let mut local = request.clone();
        local.url = format!("{}/{path}", self.origin);
        self.http.send_traced_within(&local, timeout)
    }
}
