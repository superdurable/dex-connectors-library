// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_greenhouse::{Client, project_credentials};
use dex_connectors_sdk::projectconfig::load_dex_web_project;
use dex_connectors_sdk::providerhttp::*;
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
use tempfile::NamedTempFile;

pub struct GreenhouseFixture {
    connection: NamedTempFile,
    project: dex_connectors_sdk::projectconfig::LoadedProject,
    provider: Arc<HarvestApi>,
}
impl GreenhouseFixture {
    pub fn new(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let mut connection = NamedTempFile::new()?;
        let document = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"greenhouse","connectionName":"greenhouse","modulePath":"github.com/superdurable/dex-connectors-library/connectors/greenhouse/go","provider":"greenhouse","configuration":{},"credentials":{"client_id":"test-id","client_secret":"test-secret"}
        }]});
        connection.write_all(&serde_json::to_vec(&document)?)?;
        let project = load_dex_web_project(connection.path())?;
        let store = project.connections().clone();
        Ok(Self {
            project,
            connection,
            provider: Arc::new(HarvestApi {
                operation,
                store,
                exchanges: 0.into(),
                reads: 0.into(),
            }),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project = &self.project;
        Client::from_project(project, "greenhouse")?;
        let credentials = Arc::new(project_credentials(project, "greenhouse")?);
        let http =
            ProviderHttpClient::with_transport(self.provider.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_client(
            "https://harvest.greenhouse.io/v3",
            1 << 20,
            credentials,
            http,
        )?))
    }
    pub fn verify_renewal(&self) -> Result<(), Box<dyn Error>> {
        assert_eq!(self.provider.exchanges.load(Ordering::SeqCst), 2);
        assert_eq!(self.provider.reads.load(Ordering::SeqCst), 3);
        let stored: Value = serde_json::from_slice(&std::fs::read(self.connection.path())?)?;
        let connection = &stored["connections"][0];
        assert!(connection["credentialExpiresAt"].is_string());
        assert_eq!(connection["credentials"]["access_token"], "test-bearer-2");
        assert_eq!(connection["credentials"]["client_secret"], "test-secret");
        Ok(())
    }
}
struct HarvestApi {
    operation: &'static str,
    store: dex_connectors_sdk::projectconfig::ConnectionStore,
    exchanges: AtomicUsize,
    reads: AtomicUsize,
}
impl ProviderHttpTransport for HarvestApi {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let (status, body) = if request.url == "https://auth.greenhouse.io/token" {
            assert_eq!(request.method, "POST");
            assert_eq!(timeout, Duration::from_secs(8));
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(key, value)| key.eq_ignore_ascii_case("Authorization")
                        && value == "Basic dGVzdC1pZDp0ZXN0LXNlY3JldA==")
            );
            assert_eq!(request.body, b"grant_type=client_credentials");
            let seq = self.exchanges.fetch_add(1, Ordering::SeqCst) + 1;
            (
                200,
                json!({"access_token":format!("test-bearer-{seq}"),"token_type":"Bearer","expires_in":3600}),
            )
        } else {
            assert_eq!(request.method, "GET");
            assert_eq!(timeout, Duration::from_secs(15));
            let reads = self.reads.fetch_add(1, Ordering::SeqCst);
            let expected = if reads == 0 {
                "Bearer test-bearer-1"
            } else {
                "Bearer test-bearer-2"
            };
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(k, v)| k.eq_ignore_ascii_case("Authorization") && v == expected)
            );
            let suffix = if self.operation == "GetCandidate" {
                "/candidates?fields=id%2Cfirst_name%2Clast_name&ids=9223372036854775807&per_page=1"
            } else {
                "/candidates?cursor=a%2B%2F%3D"
            };
            assert_eq!(
                request.url,
                format!("https://harvest.greenhouse.io/v3{suffix}")
            );
            if reads == 0 {
                let key = dex_connectors_sdk::projectconfig::ConnectionKey::new(
                    "greenhouse",
                    "greenhouse",
                );
                let (mut material, connection) = self.store.read_credential_material(&key).unwrap();
                material.expires_at = Some(
                    dex_connectors_sdk::Rfc3339NanoTimestamp::from_wire("2000-01-01T00:00:00Z")
                        .unwrap(),
                );
                self.store
                    .replace_credential(&key, connection.revision, &material)
                    .unwrap();
            }
            let status = match reads {
                0 => 401,
                1 => 503,
                _ => 200,
            };
            (
                status,
                json!([{"id":i64::MAX,"first_name":null,"last_name":"Candidate","email":"excluded@example.org"}]),
            )
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![(
                "Link".into(),
                "<https://harvest.greenhouse.io/v3/candidates?cursor=next%2B%2F%3D>; rel=\"next\""
                    .into(),
            )]),
            Box::new(std::io::Cursor::new(serde_json::to_vec(&body).unwrap())),
        ))
    }
}
