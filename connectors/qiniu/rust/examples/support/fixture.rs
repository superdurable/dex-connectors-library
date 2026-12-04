// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_qiniu::Client;
use dex_connectors_sdk::projectconfig::*;
use serde_json::{Value, json};
use std::{
    error::Error,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    thread::{self, JoinHandle},
    time::Duration,
};
use tiny_http::{Response, Server};

pub struct RecordedProvider {
    pub scenario: Value,
    pub calls: Arc<AtomicUsize>,
    endpoint: String,
    server: Option<JoinHandle<()>>,
    stop: Arc<std::sync::atomic::AtomicBool>,
}
impl RecordedProvider {
    pub fn new() -> Result<Self, Box<dyn Error>> {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == "listBuckets-listed")
            .unwrap()
            .clone();
        let http = Server::http("127.0.0.1:0").map_err(|err| err.to_string())?;
        let endpoint = format!("http://{}/gateway", http.server_addr());
        let calls = Arc::new(AtomicUsize::new(0));
        let count = calls.clone();
        let stop = Arc::new(std::sync::atomic::AtomicBool::new(false));
        let stopping = stop.clone();
        let body = scenario["exchanges"][0]["body"]
            .as_str()
            .unwrap()
            .to_owned();
        let server = thread::spawn(move || {
            while !stopping.load(Ordering::Acquire) {
                let Some(request) = http.recv_timeout(Duration::from_millis(100)).unwrap() else {
                    continue;
                };
                let signed = request.headers().iter().any(|h| {
                    h.field.equiv("Authorization")
                        && h.value.as_str().starts_with("Qiniu test-access-key:")
                });
                let dated = request
                    .headers()
                    .iter()
                    .any(|h| h.field.equiv("X-Qiniu-Date") && h.value.as_str().len() == 16);
                let status = if request.method().as_str() != "GET"
                    || request.url() != "/gateway/buckets"
                    || !signed
                    || !dated
                {
                    403
                } else if count.fetch_add(1, Ordering::SeqCst) == 0 {
                    503
                } else {
                    200
                };
                request
                    .respond(Response::from_string(&body).with_status_code(status))
                    .unwrap();
            }
        });
        Ok(Self {
            scenario,
            calls,
            endpoint,
            server: Some(server),
            stop,
        })
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("qiniu-qiniu", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("qiniu", "qiniu"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"access_key":"test-access-key","secret_key":"test-secret-key"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":self.endpoint, "timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "qiniu",
            "qiniu",
            "github.com/superdurable/dex-connectors-library/connectors/qiniu/go",
            "qiniu",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project(&project, "qiniu")?))
    }
}
impl Drop for RecordedProvider {
    fn drop(&mut self) {
        self.stop.store(true, Ordering::Release);
        if let Some(server) = self.server.take() {
            server.join().expect("Qiniu provider fixture failed");
        }
    }
}
