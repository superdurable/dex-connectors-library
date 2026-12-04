// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_resend::{Client, Credentials, GetDomainInput};
use dex_connectors_sdk::projectconfig::ProjectConfigError;
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, CredentialError, CredentialProvider, FailureKind, OperationRef,
    Query, QueryAttempt, SecretString,
};
use std::sync::Arc;

enum KeySource {
    Unavailable,
    Missing,
    Invalid,
}
impl CredentialProvider<Credentials> for KeySource {
    fn resolve(&self, _: &Call<'_>) -> Result<Credentials, CredentialError> {
        match self {
            Self::Unavailable => Err(std::io::Error::other("temporary store failure").into()),
            Self::Missing => Err(ProjectConfigError::ObjectNotFound.into()),
            Self::Invalid => Ok(Credentials {
                api_key: SecretString::new("bad\nheader"),
            }),
        }
    }
}
struct NoDispatch;
impl dex_connectors_sdk::providerhttp::ProviderHttpTransport for NoDispatch {
    fn send(
        &self,
        _: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
        _: std::time::Duration,
    ) -> Result<
        dex_connectors_sdk::providerhttp::ProviderHttpResponse,
        dex_connectors_sdk::providerhttp::ProviderHttpError,
    > {
        panic!("dispatched with unavailable credentials")
    }
}
#[test]
fn classifies_credentials_before_dispatch() {
    let call = Call::new(
        CallId::new("24a8b425-1d06-4ee9-95d9-020cbaec0f7b"),
        ConnectionRef::new("resend", "resend"),
        OperationRef::new("resend", "getDomain"),
    )
    .unwrap();
    for (source, transient) in [
        (KeySource::Missing, false),
        (KeySource::Invalid, false),
        (KeySource::Unavailable, true),
    ] {
        let http = dex_connectors_sdk::providerhttp::ProviderHttpClient::with_transport(
            Arc::new(NoDispatch),
            std::time::Duration::from_secs(1),
        )
        .unwrap();
        let client = Arc::new(
            Client::with_http_client("https://api.resend.com", Arc::new(source), http, 256)
                .unwrap(),
        );
        let attempt = client.get_domain().invoke(
            &call,
            &GetDomainInput {
                id: "example".into(),
            },
        );
        match attempt {
            QueryAttempt::Retry {
                failure,
                retry_after_seconds,
            } => {
                assert!(transient);
                assert_eq!(failure.kind, FailureKind::Availability);
                assert_eq!(retry_after_seconds, 0.0);
            }
            QueryAttempt::Branch {
                branch, failure, ..
            } => {
                assert!(!transient);
                assert_eq!(branch, "defect");
                assert_eq!(failure.unwrap().kind, FailureKind::Authentication);
            }
        }
    }
}

#[test]
fn blank_settings_bind_manifest_defaults() {
    let config = dex_connector_resend::Config {
        base_url: String::new(),
        timeout: std::time::Duration::ZERO,
        max_response_bytes: 0,
    };
    let defaults = dex_connector_resend::Config::default();
    assert_eq!(defaults.base_url, "https://api.resend.com");
    assert_eq!(defaults.timeout, std::time::Duration::from_secs(15));
    assert_eq!(defaults.max_response_bytes, 2_097_152);
    assert!(Client::new(config, Arc::new(KeySource::Missing)).is_ok());
}
