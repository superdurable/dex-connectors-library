// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_meta_whatsapp_business::{Client, Credentials, ListPhoneNumbersInput};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, OperationRef, Query, QueryAttempt, SecretString,
    StaticCredentialProvider, providerhttp::*,
};
use std::{collections::HashMap, io::Cursor, sync::Arc, time::Duration};

struct GraphResponse(u16, &'static str);
impl ProviderHttpTransport for GraphResponse {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(
            request.url,
            "https://graph.facebook.com/v25.0/123/phone_numbers"
        );
        Ok(ProviderHttpResponse::new(
            self.0,
            ResponseHeaders::new(vec![]),
            Box::new(Cursor::new(self.1)),
        ))
    }
}

#[test]
fn errors_and_escaped_credentials_never_enter_the_page() {
    let connection = ConnectionRef::new("whatsapp-business", "whatsapp-business");
    let call = Call::new(
        CallId::new("52266001-7000-4000-8000-000000000001"),
        connection.clone(),
        OperationRef::new("whatsapp-business", "listPhoneNumbers"),
    )
    .unwrap();
    for (status, body, limit, expected) in [
        (
            403,
            r#"{"error":{"message":"synthetic-token"}}"#,
            1024,
            FailureKind::Authentication,
        ),
        (503, "synthetic-token", 1024, FailureKind::Authentication),
        (
            200,
            r#"{"data":[],"paging":{"cursors":{"after":"synthetic-\u0074oken"}}}"#,
            1024,
            FailureKind::Authentication,
        ),
        (404, "oversized", 4, FailureKind::ResponseTooLarge),
    ] {
        let provider = ProviderHttpClient::with_transport(
            Arc::new(GraphResponse(status, body)),
            Duration::from_secs(5),
        )
        .unwrap();
        let credentials = Arc::new(StaticCredentialProvider::new(HashMap::from([(
            connection.clone(),
            Credentials {
                access_token: SecretString::new("synthetic-token"),
            },
        )])));
        let client = Arc::new(
            Client::with_http_client(
                "https://graph.facebook.com/v25.0",
                limit,
                credentials,
                provider,
            )
            .unwrap(),
        );
        let outcome = client.list_phone_numbers().invoke(
            &call,
            &ListPhoneNumbersInput {
                business_account_id: "123".into(),
                after: String::new(),
            },
        );
        let QueryAttempt::Branch {
            value,
            failure: Some(failure),
            ..
        } = outcome
        else {
            panic!("expected terminal branch")
        };
        assert!(value.numbers.is_empty() && value.next_cursor.is_empty());
        assert_eq!(failure.kind, expected);
        assert!(!failure.message.contains("synthetic-token"));
    }
}
