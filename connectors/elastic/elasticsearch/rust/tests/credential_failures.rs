// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_elastic_elasticsearch::{Client, Config, Credentials, GetDocumentInput};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, CredentialError, CredentialProvider, FailureKind, OperationRef,
    Query, QueryAttempt, ReauthorizationRequiredError, projectconfig::ProjectConfigError,
};
use std::sync::Arc;

struct FailedCredentials(fn() -> CredentialError);
impl CredentialProvider<Credentials> for FailedCredentials {
    fn resolve(&self, _: &Call<'_>) -> Result<Credentials, CredentialError> {
        Err((self.0)())
    }
}
fn lookup(
    error: fn() -> CredentialError,
) -> QueryAttempt<dex_connector_elastic_elasticsearch::RetrievedDocument> {
    let provider = Arc::new(
        Client::new(
            Config {
                cluster_url: "https://cluster.example".into(),
                ..Config::default()
            },
            Arc::new(FailedCredentials(error)),
        )
        .unwrap(),
    );
    let call = Call::new(
        CallId::new("388bc80a-92a6-58f1-a542-b505391c071d"),
        ConnectionRef::new("elasticsearch", "elasticsearch"),
        OperationRef::new("elasticsearch", "getDocument"),
    )
    .unwrap();
    provider.get_document().invoke(
        &call,
        &GetDocumentInput {
            index: "products".into(),
            document_id: "sku-42".into(),
        },
    )
}
#[test]
fn transient_and_terminal_project_credential_failures() {
    for error in [
        (|| "connection is not configured".into()) as fn() -> CredentialError,
        || Box::new(ProjectConfigError::BrokerUnavailable("offline".into())),
        || Box::new(std::io::Error::other("store unavailable")),
    ] {
        assert!(
            matches!(lookup(error),QueryAttempt::Retry{failure,..} if failure.kind==FailureKind::Availability)
        );
    }
    for error in [
        (|| Box::new(ReauthorizationRequiredError::default())) as fn() -> CredentialError,
        || Box::new(ProjectConfigError::ObjectNotFound),
        || Box::new(ProjectConfigError::ConnectionNotSelected),
        || Box::new(ProjectConfigError::BrokerRejected("denied".into())),
        || {
            Box::new(ProjectConfigError::Invalid(
                "project credential decoding failed".into(),
            ))
        },
    ] {
        assert!(
            matches!(lookup(error),QueryAttempt::Branch{branch,failure:Some(failure),..} if branch=="defect" && failure.kind==FailureKind::Authentication)
        );
    }
}
