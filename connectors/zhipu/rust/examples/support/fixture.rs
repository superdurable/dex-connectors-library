// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_zhipu::Client;
use dex_connectors_sdk::providerhttp::{
    ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse, ProviderHttpTransport,
    ResponseHeaders,
};
use serde_json::{Value, json};
use std::{
    error::Error,
    io::Write,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};
pub struct CompletionFixture {
    pub expected: Value,
    settings: tempfile::NamedTempFile,
    transport: Arc<CompletionTransport>,
}
impl CompletionFixture {
    pub fn start(operation: &str) -> Result<Self, Box<dyn Error>> {
        let recorded: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-generated");
        let scenario = recorded["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["name"] == name)
            .unwrap();
        let mut settings = tempfile::NamedTempFile::new()?;
        let document = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"zhipu","provider":"zhipu","connectionName":"zhipu","modulePath":"github.com/superdurable/dex-connectors-library/connectors/zhipu/go",
            "configuration":{"model":"fixture-model","timeout":7000000000i64},"credentials":{"api_key":"REDACTED_ZHIPU_API_KEY"}
        }]});
        settings.write_all(&serde_json::to_vec(&document)?)?;
        Ok(Self {
            expected: scenario["expected"]["output"].clone(),
            settings,
            transport: Arc::new(CompletionTransport {
                exchange: scenario["exchanges"][0].clone(),
                calls: AtomicUsize::new(0),
            }),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project_with_transport(
            &project,
            "zhipu",
            Some(self.transport.clone()),
        )?))
    }
    pub fn verify(&self) {
        assert_eq!(self.transport.calls.load(Ordering::SeqCst), 2);
    }
}
struct CompletionTransport {
    exchange: Value,
    calls: AtomicUsize,
}
impl ProviderHttpTransport for CompletionTransport {
    fn send(
        &self,
        req: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(timeout, Duration::from_secs(7));
        assert_eq!(
            req.url,
            "https://open.bigmodel.cn/api/paas/v4/chat/completions"
        );
        assert_eq!(req.method, "POST");
        let token = req
            .headers
            .iter()
            .find(|(name, _)| name.eq_ignore_ascii_case("Authorization"))
            .map(|(_, v)| v.as_str());
        assert_eq!(token, Some("Bearer REDACTED_ZHIPU_API_KEY"));
        let mut expected = self.exchange["requestBody"].clone();
        expected["model"] = json!("fixture-model");
        assert_eq!(
            serde_json::from_slice::<Value>(&req.body).unwrap(),
            expected
        );
        let status = if self.calls.fetch_add(1, Ordering::SeqCst) == 0 {
            503
        } else {
            200
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(
                self.exchange["body"].as_str().unwrap().as_bytes().to_vec(),
            )),
        ))
    }
}
