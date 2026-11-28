// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_newsapi::Client;
use serde_json::json;
use std::{error::Error, io::Write, sync::Arc, thread, time::Duration};
use tiny_http::{Response, Server, StatusCode};

pub struct NewsApi {
    settings: tempfile::NamedTempFile,
    server: thread::JoinHandle<()>,
}
impl NewsApi {
    pub fn start(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let listener = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let config = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"newsapi","connectionName":"newsapi","provider":"newsapi",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/newsapi/go",
            "configuration":{"baseUrl":format!("http://{}/v2",listener.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"api_key":"fixture-key"}
        }]});
        settings.write_all(&serde_json::to_vec(&config)?)?;
        let server = thread::spawn(move || {
            for attempt in 1..=2 {
                let req = listener
                    .recv_timeout(Duration::from_secs(40))
                    .unwrap()
                    .expect("provider request");
                assert!(
                    req.headers()
                        .iter()
                        .any(|h| h.field.equiv("X-Api-Key") && h.value.as_str() == "fixture-key")
                );
                let (path, body) = match operation {
                    "SearchArticles" => (
                        "/v2/everything?q=space",
                        json!({"status":"ok","totalResults":21,"articles":[{"source":{"id":"paper","name":"Paper"},"title":"Morning edition","publishedAt":"2026-11-01T02:00:00+02:00"}]}),
                    ),
                    "GetTopHeadlines" => (
                        "/v2/top-headlines?country=us",
                        json!({"status":"ok","totalResults":21,"articles":[{"source":{"id":"paper","name":"Paper"},"title":"Morning edition","publishedAt":"2026-11-01T02:00:00+02:00"}]}),
                    ),
                    "ListSources" => (
                        "/v2/top-headlines/sources?language=en",
                        json!({"status":"ok","sources":[{"id":"paper","name":"Paper","language":"en"}]}),
                    ),
                    _ => unreachable!(),
                };
                assert_eq!(req.url(), path);
                let status = if attempt == 1 { 503 } else { 200 };
                req.respond(
                    Response::from_string(body.to_string()).with_status_code(StatusCode(status)),
                )
                .unwrap();
            }
        });
        Ok(Self { settings, server })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project =
            dex_connectors_sdk::projectconfig::load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "newsapi")?))
    }
    pub fn verify(self) {
        self.server.join().expect("NewsAPI provider assertions");
    }
}
