// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mixpanel::{Client, Config, Credentials, QueryProfilesInput};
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
fn lookup(error: fn() -> CredentialError) -> QueryAttempt<dex_connector_mixpanel::QueriedProfiles> {
    let provider = Arc::new(
        Client::new(
            Config {
                project_id: 42,
                ..Config::default()
            },
            Arc::new(FailedCredentials(error)),
        )
        .unwrap(),
    );
    let call = Call::new(
        CallId::new("388bc80a-92a6-58f1-a542-b505391c071d"),
        ConnectionRef::new("mixpanel", "mixpanel"),
        OperationRef::new("mixpanel", "queryProfiles"),
    )
    .unwrap();
    provider.query_profiles().invoke(
        &call,
        &QueryProfilesInput {
            distinct_id: "member".into(),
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
