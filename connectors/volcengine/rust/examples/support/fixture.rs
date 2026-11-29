// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_volcengine::Client;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct RecordedProviderServer {
    pub expected: serde_json::Value,
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl RecordedProviderServer {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = serde_json::json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"volcengine","connectionName":"volcengine","provider":"volcengine",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/volcengine/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0,"region":"cn-shanghai","service":"ecs_test"},
            "credentials":{"access_key_id":"AKLTtest-access-key","secret_access_key":"test-secret-access-key"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-success");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let expected = scenario["expected"]["output"].clone();
        let body = scenario["exchanges"][0]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                assert_eq!(
                    req.url(),
                    "/?Action=DescribeRegions&MaxResults=20&NextToken=next-page%3D&Version=2020-04-01"
                );
                let mut bytes = Vec::new();
                req.as_reader().read_to_end(&mut bytes).unwrap();
                assert!(bytes.is_empty());
                let headers: std::collections::BTreeMap<_, _> = req
                    .headers()
                    .iter()
                    .map(|h| (h.field.to_string().to_ascii_lowercase(), h.value.as_str()))
                    .collect();
                assert_eq!(headers["accept"], "application/json");
                assert!(!headers.contains_key("idempotency-key"));
                use hmac::{Hmac, Mac};
                use sha2::{Digest, Sha256};
                fn sign(key: &[u8], value: &str) -> Vec<u8> {
                    let mut mac = Hmac::<Sha256>::new_from_slice(key).unwrap();
                    mac.update(value.as_bytes());
                    mac.finalize().into_bytes().to_vec()
                }
                let empty = hex::encode(Sha256::digest([]));
                let date = headers["x-date"];
                let seconds = chrono::NaiveDateTime::parse_from_str(date, "%Y%m%dT%H%M%SZ")
                    .unwrap()
                    .and_utc()
                    .timestamp();
                assert_eq!(headers["region"], "cn-shanghai");
                assert_eq!(headers["service"], "ecs_test");
                let query = req.url().split_once('?').unwrap().1;
                let host = headers["host"];
                let hash = hex::encode(Sha256::digest(format!(
                    "GET\n/\n{query}\nhost:{host}\nx-date:{date}\n\nhost;x-date\n{empty}"
                )));
                let scope = format!("{}/cn-shanghai/ecs_test/request", &date[..8]);
                let mut key = b"test-secret-access-key".to_vec();
                for part in scope.split('/') {
                    key = sign(&key, part);
                }
                let signature =
                    hex::encode(sign(&key, &format!("HMAC-SHA256\n{date}\n{scope}\n{hash}")));
                assert_eq!(
                    headers["authorization"],
                    format!(
                        "HMAC-SHA256 Credential=AKLTtest-access-key/{scope}, SignedHeaders=host;x-date, Signature={signature}"
                    )
                );
                assert!(chrono::Utc::now().timestamp().abs_diff(seconds) < 60);
                let status = if attempt == 1 { 503 } else { 200 };
                let response =
                    Response::from_string(body.clone()).with_status_code(StatusCode(status));
                req.respond(response).unwrap();
            }
        });
        Ok(Self {
            settings,
            server,
            expected,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "volcengine")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Volcengine provider assertions");
    }
}
