// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_google_docs::{Config, Credentials, DocsClient, GetDocumentTextInput};
use dex_connectors_sdk::providerhttp::*;
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, CredentialError, CredentialProvider, CredentialRefreshDriver,
    OperationRef, Query, QueryAttempt, SecretString,
};
use std::{
    sync::{
        Arc, Mutex,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};
const OLD: &str = "old-test-material";
const FRESH: &str = "new-test-material";
struct RejectedToken {
    can_refresh: bool,
    refreshes: AtomicUsize,
}
fn token(value: &str) -> Credentials {
    Credentials {
        access_token: SecretString::new(value),
        ..Default::default()
    }
}
impl CredentialProvider<Credentials> for RejectedToken {
    fn resolve(&self, _: &Call) -> Result<Credentials, CredentialError> {
        Ok(token(OLD))
    }
    fn supports_refresh_after_rejection(&self) -> bool {
        true
    }
    fn resolve_after_rejection(
        &self,
        _: &Call,
        _: &dyn CredentialRefreshDriver<Credentials>,
    ) -> Result<Credentials, CredentialError> {
        self.refreshes.fetch_add(1, Ordering::SeqCst);
        if self.can_refresh {
            Ok(token(FRESH))
        } else {
            Err("test exchange unavailable".into())
        }
    }
}
struct DocsService {
    headers: Mutex<Vec<String>>,
    status: u16,
    title: &'static str,
}
impl ProviderHttpTransport for DocsService {
    fn send(
        &self,
        r: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let mut headers = self.headers.lock().unwrap();
        headers.push(
            r.headers
                .iter()
                .find(|(k, _)| k.eq_ignore_ascii_case("Authorization"))
                .unwrap()
                .1
                .clone(),
        );
        let status = if headers.len() == 1 { 401 } else { self.status };
        let body = serde_json::json!({"documentId":"docA","title":self.title,"tabs":[{"tabProperties":{"tabId":"t.0"},"documentTab":{"body":{"content":[{"endIndex":2,"paragraph":{}}]}}}]}).to_string();
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(body.into_bytes())),
        ))
    }
}
#[test]
fn refresh_once_after_unauthorized() {
    for (status, title, can_refresh, expected) in [
        (200, "document title", true, "read"),
        (401, "", true, "providerRejected"),
        (401, "", false, "providerRejected"),
        (200, OLD, true, "invalidResponse"),
        (200, FRESH, true, "invalidResponse"),
    ] {
        let credentials = Arc::new(RejectedToken {
            can_refresh,
            refreshes: AtomicUsize::new(0),
        });
        let docs = Arc::new(DocsService {
            headers: Mutex::default(),
            status,
            title,
        });
        let http =
            ProviderHttpClient::with_transport(docs.clone(), Duration::from_secs(25)).unwrap();
        let client =
            DocsClient::with_http_client(Config::default(), credentials.clone(), http).unwrap();
        let call = Call::new(
            CallId::new("61a2326b-dea4-5c92-987e-58e7d98bc451"),
            ConnectionRef::new("google", "docs"),
            OperationRef::new("google-docs", "getDocumentText"),
        )
        .unwrap();
        let attempt = client.get_document_text().invoke(
            &call,
            &GetDocumentTextInput {
                document_id: "docA".into(),
                format: String::new(),
            },
        );
        assert!(matches!(attempt,QueryAttempt::Branch{branch,..} if branch==expected));
        assert_eq!(credentials.refreshes.load(Ordering::SeqCst), 1);
        let mut headers = vec![format!("Bearer {OLD}")];
        if can_refresh {
            headers.push(format!("Bearer {FRESH}"));
        }
        assert_eq!(*docs.headers.lock().unwrap(), headers);
    }
}
