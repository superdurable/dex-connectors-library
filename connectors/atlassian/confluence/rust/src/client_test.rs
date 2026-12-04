// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use crate::SearchPagesInput;
use dex_connectors_sdk::{
    CallId, ConnectionRef, OperationRef, Query,
    projectconfig::load_dex_web_project,
    providerhttp::{ProviderHttpResponse, ProviderHttpTransport, ResponseHeaders},
};
use serde_json::json;
use std::{
    io::{Cursor, Write},
    sync::atomic::{AtomicUsize, Ordering},
};

struct OAuthExchange {
    expired: bool,
    requests: AtomicUsize,
}

impl ProviderHttpTransport for OAuthExchange {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let attempt = self.requests.fetch_add(1, Ordering::SeqCst);
        let authorization = request
            .headers
            .iter()
            .find(|(key, _)| key == "Authorization")
            .map(|(_, value)| value.as_str());
        let is_token_exchange = self.expired && attempt == 0;
        let (status, body) = if is_token_exchange {
            assert_eq!(request.method, "POST");
            assert_eq!(request.url, "https://auth.atlassian.com/oauth/token");
            assert!(authorization.is_none());
            let payload: Value = serde_json::from_slice(&request.body).unwrap();
            assert_eq!(
                payload,
                json!({
                    "grant_type": "refresh_token",
                    "client_id": "fixture-application",
                    "client_secret": "fixture-client-secret",
                    "refresh_token": "fixture-previous-refresh"
                })
            );
            (
                200,
                json!({
                    "access_token": "fixture-replacement-access",
                    "refresh_token": "fixture-replacement-refresh",
                    "expires_in": 3600
                }),
            )
        } else {
            assert_eq!(attempt, usize::from(self.expired));
            assert_eq!(request.method, "GET");
            assert!(request.url.starts_with("https://api.atlassian.com/ex/confluence/11223344-a1b2-4b33-8c44-def123456789/wiki/rest/api/content/search?"));
            if self.expired {
                assert_eq!(authorization, Some("Bearer fixture-replacement-access"));
                (200, json!({"results": []}))
            } else {
                assert_eq!(authorization, Some("Bearer fixture-previous-access"));
                (401, json!({}))
            }
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![("Atl-Traceid".into(), "fixture-trace-id".into())]),
            Box::new(Cursor::new(serde_json::to_vec(&body).unwrap())),
        ))
    }
}

#[test]
fn rotates_an_expired_oauth_pair_before_searching() {
    let (result, saved, requests) = run_project_search(true);
    assert!(
        matches!(&result, QueryAttempt::Branch { branch, .. } if branch == "searched"),
        "{result:?}"
    );
    assert_eq!(requests, 2);
    assert_eq!(saved["access_token"], "fixture-replacement-access");
    assert_eq!(saved["refresh_token"], "fixture-replacement-refresh");
}

#[test]
fn a_rejected_unexpired_bearer_token_preserves_the_stored_pair() {
    let (result, saved, requests) = run_project_search(false);
    assert!(
        matches!(&result, QueryAttempt::Branch { branch, receipt, .. } if branch == "providerRejected"
            && receipt.provider_request_id == "fixture-trace-id"),
        "{result:?}"
    );
    assert_eq!(requests, 1);
    assert_eq!(saved["access_token"], "fixture-previous-access");
    assert_eq!(saved["refresh_token"], "fixture-previous-refresh");
}

fn run_project_search(expired: bool) -> (QueryAttempt<crate::SearchPagesOutput>, Value, usize) {
    let mut store = tempfile::NamedTempFile::new().unwrap();
    store.write_all(&serde_json::to_vec(&json!({
        "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
        "connections": [{
            "connectorId": "confluence", "connectionName": "confluence", "provider": "atlassian",
            "modulePath": "github.com/superdurable/dex-connectors-library/connectors/atlassian/confluence/go",
            "authMethodId": "oauth2",
            "credentialExpiresAt": if expired { "2020-01-01T00:00:00Z" } else { "2090-01-01T00:00:00Z" },
            "configuration": {"cloudId":"11223344-a1b2-4b33-8c44-def123456789"},
            "credentials": {
                "oauth_client_id": "fixture-application", "oauth_client_secret": "fixture-client-secret",
                "access_token": "fixture-previous-access", "refresh_token": "fixture-previous-refresh"
            }
        }]
    })).unwrap()).unwrap();
    let project = load_dex_web_project(store.path()).unwrap();
    let credentials = project_credentials(&project, "confluence").unwrap();
    let fixture = Arc::new(OAuthExchange {
        expired,
        requests: AtomicUsize::new(0),
    });
    let http = ProviderHttpClient::with_transport(fixture.clone(), TIMEOUT).unwrap();
    let client = Arc::new(
        Client::with_http_client(
            Config {
                cloud_id: "11223344-a1b2-4b33-8c44-def123456789".into(),
                ..Config::default()
            },
            Arc::new(credentials),
            http,
        )
        .unwrap(),
    );
    let call = Call::new(
        CallId::new("97af8bc1-70dd-444f-bde0-0b2768aca15e"),
        ConnectionRef::new("atlassian", "confluence"),
        OperationRef::new("confluence", "searchPages"),
    )
    .unwrap();
    let result = client
        .search_pages()
        .invoke(&call, &SearchPagesInput::default());
    let persisted: Value = serde_json::from_slice(&std::fs::read(store.path()).unwrap()).unwrap();
    let saved = persisted["connections"][0]["credentials"].clone();
    (result, saved, fixture.requests.load(Ordering::SeqCst))
}
