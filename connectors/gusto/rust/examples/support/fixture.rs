// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_gusto::{Client, project_credentials};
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

pub struct GustoFixture {
    connection: NamedTempFile,
    provider: Arc<EmployeeApi>,
}
impl GustoFixture {
    pub fn new(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let mut connection = NamedTempFile::new()?;
        let document = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"gusto","connectionName":"gusto","modulePath":"github.com/superdurable/dex-connectors-library/connectors/gusto/go","provider":"gusto","configuration":{"redirectUri":"https://dex.example/callback"},"credentials":{"oauth_client_id":"test-id","oauth_client_secret":"test-secret","access_token":"expired","refresh_token":"test-refresh"}
        }]});
        connection.write_all(&serde_json::to_vec(&document)?)?;
        Ok(Self {
            connection,
            provider: Arc::new(EmployeeApi {
                operation,
                exchanges: 0.into(),
                reads: 0.into(),
            }),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project = load_dex_web_project(self.connection.path())?;
        Client::from_project(&project, "gusto")?;
        let credentials = Arc::new(project_credentials(&project, "gusto")?);
        let http =
            ProviderHttpClient::with_transport(self.provider.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_client(
            "https://api.gusto.com",
            "https://dex.example/callback",
            1 << 20,
            credentials,
            http,
        )?))
    }
    pub fn verify_renewal(&self) -> Result<(), Box<dyn Error>> {
        assert_eq!(self.provider.exchanges.load(Ordering::SeqCst), 1);
        assert_eq!(self.provider.reads.load(Ordering::SeqCst), 2);
        let stored: Value = serde_json::from_slice(&std::fs::read(self.connection.path())?)?;
        let connection = &stored["connections"][0];
        assert!(connection["credentialExpiresAt"].is_string());
        assert_eq!(connection["credentials"]["access_token"], "test-bearer");
        assert_eq!(
            connection["credentials"]["oauth_client_secret"],
            "test-secret"
        );
        assert_eq!(connection["credentials"]["refresh_token"], "rotated");
        Ok(())
    }
}
struct EmployeeApi {
    operation: &'static str,
    exchanges: AtomicUsize,
    reads: AtomicUsize,
}
impl ProviderHttpTransport for EmployeeApi {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(timeout, Duration::from_secs(15));
        let (status, body) = if request.url.ends_with("/token") {
            assert_eq!(request.method, "POST");
            assert_eq!(request.url, "https://api.gusto.com/oauth/token");
            assert_eq!(
                serde_json::from_slice::<Value>(&request.body).unwrap(),
                json!({"grant_type":"refresh_token","client_id":"test-id","client_secret":"test-secret","refresh_token":"test-refresh","redirect_uri":"https://dex.example/callback"})
            );
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(key, value)| key.eq_ignore_ascii_case("Content-Type")
                        && value.starts_with("application/json"))
            );
            self.exchanges.fetch_add(1, Ordering::SeqCst);
            (
                200,
                json!({"access_token":"test-bearer","token_type":"Bearer","refresh_token":"rotated","expires_in":3600}),
            )
        } else {
            assert_eq!(request.method, "GET");
            assert_eq!(
                request
                    .headers
                    .iter()
                    .find(|(key, _)| key.eq_ignore_ascii_case("Authorization"))
                    .map(|(_, value)| value.as_str()),
                Some("Bearer test-bearer")
            );
            assert!(
                request.headers.iter().any(
                    |(k, v)| k.eq_ignore_ascii_case("X-Gusto-API-Version") && v == "2026-06-15"
                )
            );
            let lookup = self.operation == "GetEmployee";
            let path = if lookup {
                "/v1/employees/90a68db5-cb3a-4f64-bb60-c0a934ee7600"
            } else {
                "/v1/companies/7d61f73e-a18c-46a5-88e2-2bfa894657d7/employees?page=2&per=100"
            };
            assert_eq!(request.url, format!("https://api.gusto.com{path}"));
            let employee = json!({"uuid":"90A68DB5-CB3A-4F64-BB60-C0A934EE7600","company_uuid":"7D61F73E-A18C-46A5-88E2-2BFA894657D7","first_name":" Ada ","last_name":"Lovelace","email":null,"compensation":{"salary":"excluded"}});
            let body = if lookup { employee } else { json!([employee]) };
            (
                if self.reads.fetch_add(1, Ordering::SeqCst) == 0 {
                    503
                } else {
                    200
                },
                body,
            )
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(serde_json::to_vec(&body).unwrap())),
        ))
    }
}
