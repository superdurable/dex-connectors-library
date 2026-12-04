// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_freshbooks::{Client, project_credentials};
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

pub struct FreshBooksFixture {
    connection: NamedTempFile,
    provider: Arc<InvoiceApi>,
}
impl FreshBooksFixture {
    pub fn new(operation: &'static str) -> Result<Self, Box<dyn Error>> {
        let mut connection = NamedTempFile::new()?;
        let document = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"freshbooks","connectionName":"freshbooks","modulePath":"github.com/superdurable/dex-connectors-library/connectors/freshbooks/go","provider":"freshbooks","configuration":{"redirectUri":"https://dex.example/callback"},"credentials":{"oauth_client_id":"test-id","oauth_client_secret":"test-secret","access_token":"expired","refresh_token":"test-refresh"}
        }]});
        connection.write_all(&serde_json::to_vec(&document)?)?;
        Ok(Self {
            connection,
            provider: Arc::new(InvoiceApi {
                operation,
                exchanges: 0.into(),
                reads: 0.into(),
            }),
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        let project = load_dex_web_project(self.connection.path())?;
        Client::from_project(&project, "freshbooks")?;
        let credentials = Arc::new(project_credentials(&project, "freshbooks")?);
        let http =
            ProviderHttpClient::with_transport(self.provider.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_client(
            "https://api.freshbooks.com",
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
struct InvoiceApi {
    operation: &'static str,
    exchanges: AtomicUsize,
    reads: AtomicUsize,
}
impl ProviderHttpTransport for InvoiceApi {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(timeout, Duration::from_secs(15));
        let (status, body) = if request.url.ends_with("/token") {
            assert_eq!(request.method, "POST");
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
            let lookup = self.operation == "GetInvoice";
            let path = if lookup {
                "/accounting/account/KAG77/invoices/invoices/9223372036854775807"
            } else {
                "/accounting/account/KAG77/invoices/invoices?page=1&per_page=100"
            };
            assert_eq!(request.url, format!("https://api.freshbooks.com{path}"));
            let invoice = json!({"accountid":"KAG77","invoiceid":i64::MAX,"invoice_number":"0007","amount":{"amount":"-000.314159265358979323846","code":"CAD"},"payment_status":"paid","contact_email":"excluded@example.org"});
            let body = if lookup {
                json!({"response":{"result":{"invoice":invoice}}})
            } else {
                json!({"response":{"result":{"invoices":[invoice],"page":1,"pages":3,"total":201}}})
            };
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
