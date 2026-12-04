// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_doist_todoist::Client;
use dex_connectors_sdk::projectconfig::*;
use dex_connectors_sdk::providerhttp::*;
use serde_json::{Value, json};
use std::{
    error::Error,
    sync::{
        Arc, OnceLock,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

pub struct RecordedProvider {
    pub scenario: Value,
    pub calls: AtomicUsize,
    close_command_uuid: OnceLock<String>,
}
impl RecordedProvider {
    pub fn new(name: &str) -> Self {
        let fixtures: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json")).unwrap();
        let scenario = fixtures["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap()
            .clone();
        Self {
            scenario,
            calls: AtomicUsize::new(0),
            close_command_uuid: OnceLock::new(),
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
        let scope = Scope::new("todoist-status", "preview");
        let connections = ConnectionStore::new(objects.clone(), scope.clone());
        connections.replace_credential(
            &ConnectionKey::new("todoist", "todoist"),
            0,
            &CredentialMaterial {
                credentials: serde_json::from_value(
                    json!({"api_token":"todoist-test-token-never-persist"}),
                )?,
                expires_at: None,
                auth_method: "api_key".into(),
            },
        )?;
        let settings = serde_json::from_value(
            json!({"baseUrl":"https://todoist-fixture.example/api/v1","timeout":0, "maxResponseBytes":0}),
        )?;
        let entry = ConnectionConfiguration::new(
            "todoist",
            "todoist",
            "github.com/superdurable/dex-connectors-library/connectors/doist/todoist/go",
            "todoist",
            settings,
        );
        let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
        let (written, _) = configurations
            .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
        let snapshot = configurations.freeze_configuration(written.revision)?;
        let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "todoist",
            self.clone(),
        )?))
    }
}
impl ProviderHttpTransport for RecordedProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let request_index = self.calls.fetch_add(1, Ordering::SeqCst);
        let inject_first_failure = self.scenario["intermediate"].is_null();
        let exchange_index = if inject_first_failure {
            request_index.saturating_sub(1)
        } else {
            request_index
        };
        let exchange = &self.scenario["exchanges"][exchange_index];
        assert_eq!(request.method, exchange["method"]);
        let (path, query) = request.url.split_once('?').unwrap_or((&request.url, ""));
        assert_eq!(
            path,
            format!(
                "https://todoist-fixture.example{}",
                exchange["path"].as_str().unwrap()
            )
        );
        let expected_query = exchange.get("query").and_then(Value::as_object);
        let parameters: std::collections::BTreeMap<String, String> =
            form_urlencoded::parse(query.as_bytes())
                .into_owned()
                .collect();
        assert_eq!(parameters.len(), expected_query.map_or(0, |q| q.len()));
        for (key, value) in parameters {
            assert_eq!(expected_query.unwrap()[&key][0], value);
        }
        assert!(
            request
                .headers
                .iter()
                .any(|(key, value)| key == "Authorization"
                    && value == "Bearer todoist-test-token-never-persist")
        );
        let mut response_body = exchange["body"].as_str().unwrap().to_owned();
        if let Some(commands) = exchange["form"]["commands"][0].as_str() {
            let form: Vec<_> = form_urlencoded::parse(&request.body).collect();
            assert_eq!(form.len(), 1);
            assert_eq!(form[0].0, "commands");
            let sent: Value = serde_json::from_str(&form[0].1).unwrap();
            let uuid = sent[0]["uuid"].as_str().unwrap();
            assert!(!uuid.is_empty());
            assert_eq!(
                self.close_command_uuid.get_or_init(|| uuid.to_owned()),
                uuid
            );
            let recorded_id = self.scenario["callId"].as_str().unwrap();
            let expected: Value =
                serde_json::from_str(&commands.replace(recorded_id, uuid)).unwrap();
            assert_eq!(sent, expected);
            if request_index == 0 {
                return Err(ProviderHttpError::Transport(ProviderTransportError::new(
                    false,
                )));
            }
            response_body = response_body.replace(recorded_id, uuid);
        } else if let Some(body) = exchange.get("requestBody") {
            assert_eq!(
                &serde_json::from_slice::<Value>(&request.body).unwrap(),
                body
            );
        } else {
            assert!(request.body.is_empty());
        }
        let status = if inject_first_failure && request_index == 0 {
            503
        } else {
            exchange["status"].as_u64().unwrap() as u16
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(response_body.into_bytes())),
        ))
    }
}
