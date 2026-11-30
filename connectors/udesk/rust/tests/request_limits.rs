// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_udesk::{
    Client, Credentials, ListTicketStatusesInput, ListTicketStatusesOperation,
};
use dex_connectors_sdk::providerhttp::*;
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, OperationRef, Query, QueryAttempt, SecretString,
    StaticCredentialProvider,
};
use std::{
    collections::HashMap,
    sync::Arc,
    time::{Duration, SystemTime},
};

struct BoundedResponse(u16);
impl ProviderHttpTransport for BoundedResponse {
    fn send(
        &self,
        _: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_ne!(self.0, 0, "unexpected dispatch");
        Ok(ProviderHttpResponse::new(
            self.0,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(vec![0; 30])),
        ))
    }
}
#[test]
fn classifies_nonce_failure_http_status_and_body_limit() {
    let connection = ConnectionRef::new("udesk", "udesk");
    let call = Call::new(
        CallId::new("388bc80a-92a6-58f1-a542-b505391c071d"),
        connection.clone(),
        OperationRef::new("udesk", "listTicketStatuses"),
    )
    .unwrap();
    let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
        connection,
        Credentials {
            admin_email: SecretString::new("test@example.invalid"),
            api_token: SecretString::new("test-fixture-token"),
        },
    )])));
    for status in [0, 200, 401, 403] {
        let transport = ProviderHttpClient::with_transport(
            Arc::new(BoundedResponse(status)),
            Duration::from_secs(1),
        )
        .unwrap();
        let client = Arc::new(
            Client::with_http_client(
                "https://example.udesk.cn",
                credentials.clone(),
                transport,
                3,
            )
            .unwrap(),
        );
        let operation =
            ListTicketStatusesOperation::with_signing_sources(client, SystemTime::now, move || {
                (status != 0).then_some([0; 16])
            });
        let attempt = operation.invoke(&call, &ListTicketStatusesInput::default());
        match attempt {
            QueryAttempt::Retry { failure, .. } => {
                assert_eq!(status, 0);
                assert_eq!(failure.kind, FailureKind::Availability);
            }
            QueryAttempt::Branch {
                branch, failure, ..
            } => {
                let (expected, kind) = match status {
                    200 => ("invalidResponse", FailureKind::ResponseTooLarge),
                    401 => ("providerRejected", FailureKind::Authentication),
                    403 => ("providerRejected", FailureKind::Authorization),
                    _ => panic!("nonce failure must retry"),
                };
                assert_eq!(branch, expected);
                assert_eq!(failure.unwrap().kind, kind);
            }
        }
    }
}
