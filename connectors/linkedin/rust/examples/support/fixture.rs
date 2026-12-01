// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_linkedin::Client;
use dex_connectors_sdk::projectconfig::*;
use dex_connectors_sdk::providerhttp::*;
use serde_json::{Value, json};
use std::{
    error::Error,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

pub struct RecordedProvider {
    pub scenario: Value,
    pub calls: AtomicUsize,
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
        }
    }
    pub fn client(self: &Arc<Self>) -> Result<(Arc<Client>, ConnectionStore), Box<dyn Error>> {
        let (project, connections) =
            project_with_credentials(json!({"access_token":"one-use-token"}))?;
        Ok((
            Arc::new(Client::with_http_client(
                dex_connector_linkedin::Config::default(),
                Arc::new(dex_connector_linkedin::project_credentials(
                    &project,
                    "linkedin-profile",
                )?),
                ProviderHttpClient::with_transport(self.clone(), Duration::from_secs(15))?,
            )?),
            connections,
        ))
    }
}
fn project_with_credentials(
    fields: Value,
) -> Result<(LoadedProject, ConnectionStore), Box<dyn Error>> {
    let objects: Arc<dyn ObjectStore> = Arc::new(InMemoryObjectStore::new());
    let scope = Scope::new("linkedin-profile", "preview");
    let connections = ConnectionStore::new(objects.clone(), scope.clone());
    connections.replace_credential(
        &ConnectionKey::new("linkedin", "linkedin-profile"),
        0,
        &CredentialMaterial {
            credentials: serde_json::from_value(fields)?,
            expires_at: None,
            auth_method: "oauth2".into(),
        },
    )?;
    let settings = serde_json::from_value(
        json!({"userInfoUrl":"https://api.linkedin.com/v2/userinfo","timeout":0, "maxResponseBytes":0}),
    )?;
    let entry = ConnectionConfiguration::new(
        "linkedin",
        "linkedin-profile",
        "github.com/superdurable/dex-connectors-library/connectors/linkedin/go",
        "linkedin",
        settings,
    );
    let configurations = ConfigurationStore::new(objects.clone(), scope.clone())?;
    let (written, _) = configurations
        .write_configuration(0, &Configuration::new(scope.clone(), 1, vec![entry]))?;
    let snapshot = configurations.freeze_configuration(written.revision)?;
    let project = load_project_from_object_store(objects, scope, snapshot, None, None)?;
    Ok((project, connections))
}
impl ProviderHttpTransport for RecordedProvider {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let index = self.calls.fetch_add(1, Ordering::SeqCst);
        let exchange = &self.scenario["exchanges"][0];
        assert_eq!(request.method, "GET");
        assert_eq!(request.url, "https://api.linkedin.com/v2/userinfo");
        let token = request
            .headers
            .iter()
            .find(|(k, _)| k.eq_ignore_ascii_case("Authorization"))
            .expect("authorization");
        assert_eq!(
            token.1,
            if index < 2 {
                "Bearer one-use-token"
            } else {
                "Bearer rotated-token"
            }
        );
        let status = if index == 0 { 503 } else { 200 };
        let response_body = exchange["body"].as_str().unwrap();
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(response_body.as_bytes().to_vec())),
        ))
    }
}

struct RejectedBearer {
    connections: ConnectionStore,
    expire: bool,
    oversized: bool,
    replacement_status: u16,
    requests: std::sync::Mutex<Vec<&'static str>>,
}
impl ProviderHttpTransport for RejectedBearer {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let mut requests = self.requests.lock().unwrap();
        let (status, body) = if request.method == "POST" {
            assert_eq!(request.url, "https://www.linkedin.com/oauth/v2/accessToken");
            assert!(
                form_urlencoded::parse(&request.body)
                    .any(|(name, value)| name == "refresh_token" && value == "example-refresh")
            );
            requests.push("renew");
            (200,json!({"access_token":"replacement","refresh_token":"new-refresh","scope":"openid profile email","token_type":"Bearer","expires_in":3600}).to_string().into_bytes())
        } else {
            assert_eq!(request.url, "https://api.linkedin.com/v2/userinfo");
            let (_, authorization) = request
                .headers
                .iter()
                .find(|(name, _)| name.eq_ignore_ascii_case("Authorization"))
                .unwrap();
            if authorization == "Bearer replacement" {
                requests.push("read");
                (
                    self.replacement_status,
                    br#"{"sub":"member","email":"a@example.com","email_verified":true}"#.to_vec(),
                )
            } else {
                assert_eq!(authorization, "Bearer one-use-token");
                requests.push("reject");
                if self.expire {
                    let key = ConnectionKey::new("linkedin", "linkedin-profile");
                    let (mut material, connection) =
                        self.connections.read_credential_material(&key).unwrap();
                    material.expires_at = Some(
                        dex_connectors_sdk::Rfc3339NanoTimestamp::from_wire("2000-01-01T00:00:00Z")
                            .unwrap(),
                    );
                    self.connections
                        .replace_credential(&key, connection.revision, &material)
                        .unwrap();
                }
                (401, vec![0; if self.oversized { 1025 } else { 0 }])
            }
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(body)),
        ))
    }
}

#[test]
fn rejected_bearers_renew_once_only_after_expiry_and_a_bounded_read() -> Result<(), Box<dyn Error>>
{
    use dex_connectors_sdk::{Call, CallId, ConnectionRef, OperationRef, Query, QueryAttempt};
    for (expire, oversized, status, expected_branch, renewed) in [
        (true, false, 200, "profileLoaded", true),
        (true, false, 401, "authorizationRevoked", true),
        (false, false, 200, "authorizationRevoked", false),
        (true, true, 200, "invalidResponse", false),
    ] {
        let (project, connections) = project_with_credentials(
            json!({"access_token":"one-use-token","refresh_token":"example-refresh","oauth_client_id":"example-client","oauth_client_secret":"example-secret"}),
        )?;
        let transport = Arc::new(RejectedBearer {
            connections,
            expire,
            oversized,
            replacement_status: status,
            requests: Default::default(),
        });
        let client = Arc::new(Client::with_http_client(
            dex_connector_linkedin::Config {
                max_response_bytes: 1024,
                ..Default::default()
            },
            Arc::new(dex_connector_linkedin::project_credentials(
                &project,
                "linkedin-profile",
            )?),
            ProviderHttpClient::with_transport(transport.clone(), Duration::from_secs(15))?,
        )?);
        let call = Call::new(
            CallId::new("50000000-0000-4000-8000-000000000001"),
            ConnectionRef::new("linkedin", "linkedin-profile"),
            OperationRef::new("linkedin", "getAuthenticatedProfile"),
        )?;
        let QueryAttempt::Branch { branch, .. } = client
            .get_authenticated_profile()
            .invoke(&call, &Default::default())
        else {
            panic!("unexpected retry")
        };
        assert_eq!(branch, expected_branch);
        let requests = transport.requests.lock().unwrap();
        assert_eq!(
            requests.as_slice(),
            if renewed {
                &["reject", "renew", "read"][..]
            } else {
                &["reject"][..]
            }
        );
        let (stored, _) = transport
            .connections
            .read_credential_material(&ConnectionKey::new("linkedin", "linkedin-profile"))?;
        assert_eq!(
            stored.credentials["refresh_token"],
            if renewed {
                "new-refresh"
            } else {
                "example-refresh"
            }
        );
    }
    Ok(())
}
