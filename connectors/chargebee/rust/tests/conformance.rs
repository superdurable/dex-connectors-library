// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_chargebee::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("chargebee", "https://fixture.chargebee.com", |scenario| {
        let token = "sample-chargebee-api-token";
        let limit = if scenario.name.ends_with("-smallLimit") {
            16
        } else {
            1048576
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(token),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://fixture.chargebee.com",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getSubscription" => scenario.check(client.get_subscription()),
            "listSubscriptions" => scenario.check(client.list_subscriptions()),
            "getCustomer" => scenario.check(client.get_customer()),
            "listCustomers" => scenario.check(client.list_customers()),
            "getInvoice" => scenario.check(client.get_invoice()),
            "listInvoices" => scenario.check(client.list_invoices()),
            "getEvent" => scenario.check(client.get_event()),
            "listEvents" => scenario.check(client.list_events()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}

#[test]
fn rejects_unusable_basic_usernames_before_dispatch() {
    use dex_connector_chargebee::GetCustomerInput;
    use dex_connectors_sdk::providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport,
    };
    use dex_connectors_sdk::{
        Call, CallId, ConnectionRef, FailureKind, OperationRef, Query, QueryAttempt,
    };
    use std::time::Duration;
    struct NoDispatch;
    impl ProviderHttpTransport for NoDispatch {
        fn send(
            &self,
            _: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            panic!("unexpected provider request")
        }
    }
    let connection = ConnectionRef::new("chargebee", "chargebee");
    let call = Call::new(
        CallId::new("34c569b2-7283-4bf6-8a20-1fc521990b97"),
        connection.clone(),
        OperationRef::new("chargebee", "getCustomer"),
    )
    .unwrap();
    for key in ["", "example:username", "example\nusername"] {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            connection.clone(),
            SecretString::new(key),
        )]));
        let http =
            ProviderHttpClient::with_transport(Arc::new(NoDispatch), Duration::from_secs(15))
                .unwrap();
        let client = Arc::new(
            Client::with_http_client(
                "https://fixture.chargebee.com",
                1048576,
                Arc::new(credentials),
                http,
            )
            .unwrap(),
        );
        let attempt = client.get_customer().invoke(
            &call,
            &GetCustomerInput {
                customer_id: "customer_1".into(),
            },
        );
        let QueryAttempt::Branch {
            branch,
            failure: Some(failure),
            ..
        } = attempt
        else {
            panic!("expected a credential defect");
        };
        assert_eq!(branch, "defect");
        assert_eq!(failure.kind, FailureKind::Authentication);
    }
}
