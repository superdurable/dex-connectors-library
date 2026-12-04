// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_alibaba::Client;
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
            "connectorId":"alibaba","connectionName":"alibaba","provider":"alibaba",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/alibaba/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"access_key_id":"test-access-key-id","access_key_secret":"test-access-key-secret"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-fetched");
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
            let mut nonces = std::collections::BTreeSet::new();
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Get);
                assert_eq!(req.url(), "/");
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
                let date = headers["x-acs-date"];
                let seconds = chrono::DateTime::parse_from_rfc3339(date)
                    .unwrap()
                    .timestamp();
                let nonce = headers["x-acs-signature-nonce"];
                assert_eq!(nonce.len(), 32);
                assert!(
                    nonce
                        .bytes()
                        .all(|c| c.is_ascii_digit() || matches!(c, b'a'..=b'f'))
                        && nonces.insert(nonce.to_owned())
                );
                assert_eq!(headers["x-acs-action"], "DescribeRegions");
                assert_eq!(headers["x-acs-version"], "2014-05-26");
                assert_eq!(headers["x-acs-content-sha256"], empty);
                let names = "host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version";
                let canonical_headers = names
                    .split(';')
                    .map(|n| format!("{n}:{}\n", headers[n]))
                    .collect::<String>();
                let hash = hex::encode(Sha256::digest(format!(
                    "GET\n/\n\n{canonical_headers}\n{names}\n{empty}"
                )));
                let signature = hex::encode(sign(
                    b"test-access-key-secret",
                    &format!("ACS3-HMAC-SHA256\n{hash}"),
                ));
                assert_eq!(
                    headers["authorization"],
                    format!(
                        "ACS3-HMAC-SHA256 Credential=test-access-key-id,SignedHeaders={names},Signature={signature}"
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
        Ok(Arc::new(Client::from_project(&project, "alibaba")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Alibaba provider assertions");
    }
}
