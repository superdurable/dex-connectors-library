// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_oauth2_http::Client;
use dex_connectors_sdk::projectconfig::load_dex_web_project;
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::io::Write;
use std::sync::Arc;
use std::thread;
use std::time::Duration;
use tiny_http::{Header, Response, Server};

const CONNECTION_NAME: &str = "oauth2-http-api";
const ACCESS: &str = "new-fixture-access-token";
const REFRESH: &str = "new-fixture-refresh-token";

pub struct ApiReply {
    pub method: &'static str,
    pub path: &'static str,
    pub request_body: &'static str,
    pub status: u16,
    pub response_body: &'static str,
}

pub struct ProviderFixture {
    pub client: Arc<Client>,
    server: Arc<Server>,
    storage: tempfile::NamedTempFile,
    provider: thread::JoinHandle<()>,
}

impl ProviderFixture {
    pub fn start(replies: Vec<ApiReply>) -> Self {
        let server = Arc::new(Server::http("127.0.0.1:0").unwrap());
        let origin = format!("http://{}", server.server_addr());
        let mut storage = tempfile::NamedTempFile::new().unwrap();
        storage.write_all(&serde_json::to_vec(&json!({
            "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
            "connections": [{
                "connectorId": "oauth2-http", "connectionName": CONNECTION_NAME, "provider": "oauth2-http",
                "modulePath": "github.com/superdurable/dex-connectors-library/connectors/superdurable/oauth2-http/go",
                "authMethodId": "oauth2", "credentialExpiresAt": "2019-01-01T00:00:00Z",
                "configuration": {
                    "authorizationEndpoint": format!("{origin}/authorize"),
                    "tokenEndpoint": format!("{origin}/token"), "apiBaseUrl": format!("{origin}/api"),
                    "scopes": ["profile"], "requestTimeout": "4s"
                },
                "credentials": {
                    "oauth_client_id": "fixture-id", "oauth_client_secret": "fixture-secret",
                    "access_token": "old-fixture-access", "refresh_token": "old-refresh"
                }
            }]
        })).unwrap()).unwrap();
        let project = load_dex_web_project(storage.path()).unwrap();
        let client = Arc::new(Client::from_project(&project, CONNECTION_NAME).unwrap());

        let fixture_server = server.clone();
        let provider = thread::spawn(move || {
            let mut request = fixture_server
                .recv_timeout(Duration::from_secs(25))
                .unwrap()
                .expect("OAuth refresh");
            assert_eq!(request.method().as_str(), "POST");
            assert_eq!(request.url(), "/token");
            let mut form = Vec::new();
            request.as_reader().read_to_end(&mut form).unwrap();
            let fields: BTreeMap<_, _> = form_urlencoded::parse(&form).collect();
            assert_eq!(
                json!(fields),
                json!({"grant_type":"refresh_token","refresh_token":"old-refresh",
                "client_id":"fixture-id","client_secret":"fixture-secret"})
            );
            respond(
                request,
                200,
                json!({"access_token": ACCESS, "refresh_token": REFRESH,
                "token_type": "Bearer", "expires_in": 3600})
                .to_string(),
            );

            for reply in replies {
                let mut request = fixture_server
                    .recv_timeout(Duration::from_secs(25))
                    .unwrap()
                    .expect("API request");
                assert_eq!(request.method().as_str(), reply.method);
                assert_eq!(request.url(), reply.path);
                let authorization = request
                    .headers()
                    .iter()
                    .find(|header| header.field.equiv("Authorization"))
                    .expect("authorization");
                assert_eq!(authorization.value.as_str(), format!("Bearer {ACCESS}"));
                let mut body = String::new();
                request.as_reader().read_to_string(&mut body).unwrap();
                assert_eq!(body, reply.request_body);
                respond(request, reply.status, reply.response_body.to_owned());
            }
        });
        Self {
            client,
            server,
            storage,
            provider,
        }
    }

    pub fn verify(self) {
        self.provider.join().expect("provider fixture");
        assert!(
            self.server.try_recv().unwrap().is_none(),
            "unexpected provider request"
        );
        let stored: Value =
            serde_json::from_slice(&std::fs::read(self.storage.path()).unwrap()).unwrap();
        let credentials = &stored["connections"][0]["credentials"];
        assert_eq!(credentials["access_token"], ACCESS);
        assert_eq!(credentials["refresh_token"], REFRESH);
    }
}

fn respond(request: tiny_http::Request, status: u16, message: String) {
    request
        .respond(
            Response::from_string(message)
                .with_status_code(status)
                .with_header(Header::from_bytes("Content-Type", "application/json").unwrap()),
        )
        .unwrap();
}
