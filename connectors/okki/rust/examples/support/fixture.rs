// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_okki::{Client, project_credentials};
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

pub struct OkkiFixture {
    connection: NamedTempFile,
    project: dex_connectors_sdk::projectconfig::LoadedProject,
    provider: Arc<FieldsApi>,
}
impl OkkiFixture {
    pub fn new() -> Result<Self, Box<dyn Error>> {
        let mut connection = NamedTempFile::new()?;
        let document = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"okki","connectionName":"okki","modulePath":"github.com/superdurable/dex-connectors-library/connectors/okki/go","provider":"okki","configuration":{},"credentials":{"client_id":"test-id","client_secret":"test-secret"}
        }]});
        connection.write_all(&serde_json::to_vec(&document)?)?;
        let project = load_dex_web_project(connection.path())?;
        let store = project.connections().clone();
        Ok(Self {
            project,
            connection,
            provider: Arc::new(FieldsApi {
                store,
                exchanges: 0.into(),
                reads: 0.into(),
            }),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project = &self.project;
        Client::from_project(project, "okki")?;
        let credentials = Arc::new(project_credentials(project, "okki")?);
        let http =
            ProviderHttpClient::with_transport(self.provider.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_client(
            "https://api-sandbox.xiaoman.cn",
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
struct FieldsApi {
    store: dex_connectors_sdk::projectconfig::ConnectionStore,
    exchanges: AtomicUsize,
    reads: AtomicUsize,
}
impl ProviderHttpTransport for FieldsApi {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let (status, body) = if request.url
            == "https://api-sandbox.xiaoman.cn/v1/oauth2/access_token"
        {
            assert_eq!(request.method, "POST");
            assert_eq!(timeout, Duration::from_secs(15));
            assert!(
                !request
                    .headers
                    .iter()
                    .any(|(k, _)| k.eq_ignore_ascii_case("Authorization"))
            );
            let form: std::collections::BTreeMap<_, _> =
                form_urlencoded::parse(&request.body).collect();
            assert_eq!(
                json!(form),
                json!({"client_id":"test-id","client_secret":"test-secret","grant_type":"client_credentials","scope":"company"})
            );
            let seq = self.exchanges.fetch_add(1, Ordering::SeqCst) + 1;
            (
                200,
                json!({"access_token":format!("test-bearer-{seq}"),"token_type":"Bearer"}),
            )
        } else {
            assert_eq!(request.method, "GET");
            assert_eq!(timeout, Duration::from_secs(15));
            let reads = self.reads.fetch_add(1, Ordering::SeqCst);
            let expected = if reads == 0 {
                "test-bearer-1"
            } else {
                "test-bearer-2"
            };
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(k, v)| k.eq_ignore_ascii_case("Authorization") && v == expected)
            );
            assert_eq!(
                request.url,
                "https://api-sandbox.xiaoman.cn/v1/company/fields?type=company"
            );
            if reads == 0 {
                let key = dex_connectors_sdk::projectconfig::ConnectionKey::new("okki", "okki");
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
                json!({"code":200,"data":[{"id":9223372036854775807123_u128,"name":"阶段","field_type":7,"default":"excluded"}]}),
            )
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(serde_json::to_vec(&body).unwrap())),
        ))
    }
}
