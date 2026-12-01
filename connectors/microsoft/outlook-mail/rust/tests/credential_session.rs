// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_microsoft_outlook_mail::{Client, Config, Credentials, GetMessageInput};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, CredentialError, CredentialProvider, CredentialRefreshDriver,
    FailureKind, OperationRef, Query, QueryAttempt, SecretString,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    },
};
use std::{
    io::Cursor,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

#[derive(Default)]
struct RotatingProvider(AtomicUsize);

impl CredentialProvider<Credentials> for RotatingProvider {
    fn resolve(&self, _: &Call<'_>) -> Result<Credentials, CredentialError> {
        Ok(delegated("original-token"))
    }

    fn supports_refresh_after_rejection(&self) -> bool {
        true
    }

    fn resolve_after_rejection(
        &self,
        _: &Call<'_>,
        _: &dyn CredentialRefreshDriver<Credentials>,
    ) -> Result<Credentials, CredentialError> {
        self.0.fetch_add(1, Ordering::SeqCst);
        Ok(delegated("replacement-token"))
    }
}

#[derive(Default)]
struct Graph(AtomicUsize);

impl ProviderHttpTransport for Graph {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let send = self.0.fetch_add(1, Ordering::SeqCst);
        let token = if send == 0 {
            "Bearer original-token"
        } else {
            "Bearer replacement-token"
        };
        assert!(
            request
                .headers
                .iter()
                .any(|(name, value)| name == "Authorization" && value == token)
        );
        assert_eq!(request.url.contains("/attachments?"), send == 2);
        let (status, body) = match send {
            0 | 2 => (401, r#"{}"#),
            1 => (200, r#"{"id":"message1","hasAttachments":true}"#),
            _ => panic!(
                "An attachment rejection must not trigger another refresh in the same attempt"
            ),
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(Cursor::new(body.as_bytes().to_vec())),
        ))
    }
}

#[test]
fn keeps_the_refreshed_access_token_for_attachments_without_another_refresh() {
    let credentials = Arc::new(RotatingProvider::default());
    let graph = Arc::new(Graph::default());
    let http = ProviderHttpClient::with_transport(graph.clone(), Duration::from_secs(20)).unwrap();
    let client = Arc::new(
        Client::with_http_clients(
            Config::default(),
            credentials.clone(),
            http.clone(),
            http,
            None,
        )
        .unwrap(),
    );
    let call = Call::new(
        CallId::new("25eb4513-cec4-5445-b808-7e27320923bf"),
        ConnectionRef::new("microsoft", "outlook-mail-support"),
        OperationRef::new("outlook-mail", "getMessage"),
    )
    .unwrap();
    let attempt = client.get_message().invoke(
        &call,
        &GetMessageInput {
            message_id: "message1".into(),
        },
    );
    let QueryAttempt::Branch {
        branch,
        failure: Some(failure),
        ..
    } = attempt
    else {
        panic!("Expected a definite Graph authentication rejection");
    };
    assert_eq!(branch, "providerRejected");
    assert_eq!(failure.kind, FailureKind::Authentication);
    assert_eq!(credentials.0.load(Ordering::SeqCst), 1);
    assert_eq!(graph.0.load(Ordering::SeqCst), 3);
}

fn delegated(token: &str) -> Credentials {
    Credentials {
        auth_method: "microsoft-oauth".into(),
        access_token: SecretString::new(token),
        refresh_token: SecretString::new(""),
        client_id: String::new(),
        client_secret: SecretString::new(""),
        tenant_id: String::new(),
    }
}
