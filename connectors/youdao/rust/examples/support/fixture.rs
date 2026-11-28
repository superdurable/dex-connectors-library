// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_youdao::Client;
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
            "connectorId":"youdao","connectionName":"youdao","provider":"youdao",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/youdao/go",
            "configuration":{"baseUrl":format!("http://{}",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"appKey":"test-app","appSecret":"REDACTED_APP_SECRET"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let recorded: serde_json::Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let name = format!("{operation}-translated");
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
        let path = format!("{}", scenario["exchanges"][0]["path"].as_str().unwrap());
        let exchange = &scenario["exchanges"][0];
        let form = exchange["form"].clone();
        let server = thread::spawn(move || {
            let mut salts = std::collections::HashSet::new();
            for attempt in 1..=2 {
                let mut req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert_eq!(req.method(), &tiny_http::Method::Post);
                assert_eq!(req.url(), path);
                assert!(req.headers().iter().any(|h| h.field.equiv("Content-Type")
                    && h.value.as_str() == "application/x-www-form-urlencoded"));
                let mut bytes = Vec::new();
                req.as_reader().read_to_end(&mut bytes).unwrap();
                let mut actual = std::collections::BTreeMap::<String, Vec<String>>::new();
                for (key, value) in form_urlencoded::parse(&bytes) {
                    actual
                        .entry(key.into_owned())
                        .or_default()
                        .push(value.into_owned());
                }
                use sha2::{Digest, Sha256};
                let salt = &actual["salt"][0];
                assert!(salt.len() == 32 && salt.bytes().all(|b| b.is_ascii_hexdigit()));
                assert!(salts.insert(salt.clone()));
                let time = &actual["curtime"][0];
                let seconds = time.parse::<u64>().unwrap();
                assert!(
                    std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)
                        .unwrap()
                        .as_secs()
                        .abs_diff(seconds)
                        < 60
                );
                let signed = format!(
                    "test-app{}{}{}REDACTED_APP_SECRET",
                    form["q"][0].as_str().unwrap(),
                    salt,
                    time
                );
                assert_eq!(
                    actual["sign"][0],
                    hex::encode(Sha256::digest(signed.as_bytes()))
                );
                for key in ["salt", "curtime", "sign"] {
                    actual.insert(key.into(), vec![form[key][0].as_str().unwrap().into()]);
                }
                assert_eq!(serde_json::json!(actual), form);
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
        Ok(Arc::new(Client::from_project(&project, "youdao")?))
    }
    pub fn verify(self) {
        self.server.join().expect("Youdao provider assertions");
    }
}
