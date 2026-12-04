// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use axum::{
    Router,
    body::Bytes,
    http::{HeaderMap, Method, StatusCode, Uri},
};
use dex_connector_plaid::Client;
use dex_connectors_sdk::projectconfig::*;
use serde_json::{Value, json};
use std::{
    error::Error,
    net::TcpListener,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    thread::JoinHandle,
};

pub struct RecordedProvider {
    pub scenario: Value,
    pub calls: Arc<AtomicUsize>,
    base_url: String,
    shutdown: Option<tokio::sync::oneshot::Sender<()>>,
    server: Option<JoinHandle<()>>,
}
impl RecordedProvider {
    pub fn new(name: &str) -> Result<Self, Box<dyn Error>> {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap()
            .clone();
        let listener = TcpListener::bind(("127.0.0.1", 0))?;
        listener.set_nonblocking(true)?;
        let base_url = format!("http://{}", listener.local_addr()?);
        let calls = Arc::new(AtomicUsize::new(0));
        let observed = calls.clone();
        let exchange = scenario["exchanges"][0].clone();
        let removal = scenario["operation"] == "removeItem";
        let (shutdown, stop) = tokio::sync::oneshot::channel();
        let app=Router::new().fallback(move |method:Method,uri:Uri,headers:HeaderMap,body:Bytes|{
            let index=observed.fetch_add(1,Ordering::SeqCst);
            let exchange=exchange.clone();
            async move {
                let headers_match=exchange["requestHeaders"].as_object().unwrap().iter().all(|(key,values)|
                    headers.get(key).and_then(|v|v.to_str().ok())==values[0].as_str());
                if method!=Method::POST || Some(uri.path())!=exchange["path"].as_str() || !headers_match ||
                    serde_json::from_slice::<Value>(&body).ok().as_ref()!=Some(&exchange["requestBody"]) {
                    return (StatusCode::FORBIDDEN,r#"{"error_type":"INVALID_REQUEST","error_code":"UNEXPECTED_TEST_REQUEST"}"#.to_owned());
                }
                if index==0 && removal {return (StatusCode::OK,"{}".into());}
                if index==0 {return (StatusCode::SERVICE_UNAVAILABLE,String::new());}
                (StatusCode::from_u16(exchange["status"].as_u64().unwrap() as u16).unwrap(),exchange["body"].as_str().unwrap().into())
            }
        });
        let server = std::thread::spawn(move || {
            let executor = tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()
                .unwrap();
            executor.block_on(async {
                axum::serve(tokio::net::TcpListener::from_std(listener).unwrap(), app)
                    .with_graceful_shutdown(async {
                        let _ = stop.await;
                    })
                    .await
                    .unwrap();
            });
        });
        Ok(Self {
            scenario,
            calls,
            base_url,
            shutdown: Some(shutdown),
            server: Some(server),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("plaid-plaid", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("plaid", "plaid"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"client_id":"sample-plaid-client-id","secret":"sample-plaid-secret","access_token":"sample-plaid-access-token"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl": self.base_url,"timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "plaid",
            "plaid",
            "github.com/superdurable/dex-connectors-library/connectors/plaid/go",
            "plaid",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project(&project, "plaid")?))
    }
}

impl Drop for RecordedProvider {
    fn drop(&mut self) {
        if let Some(shutdown) = self.shutdown.take() {
            let _ = shutdown.send(());
        }
        if let Some(server) = self.server.take() {
            server.join().expect("loopback Plaid provider");
        }
    }
}
