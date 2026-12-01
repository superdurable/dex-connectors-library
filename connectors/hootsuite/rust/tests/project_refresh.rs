// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_hootsuite::{Client, ListSocialProfilesInput, project_credentials};
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, OperationRef, Query, QueryAttempt,
    projectconfig::load_dex_web_project,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        ProviderHttpTransport, ResponseHeaders,
    },
};
use serde_json::{Value, json};
use std::{
    collections::BTreeMap,
    io::{Cursor, Write},
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

#[derive(Default)]
struct ExchangeRecorder {
    refreshes: AtomicUsize,
    reads: AtomicUsize,
}

impl ProviderHttpTransport for ExchangeRecorder {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        let auth = request
            .headers
            .iter()
            .find(|(name, _)| name.eq_ignore_ascii_case("Authorization"))
            .unwrap()
            .1
            .as_str();
        let response = match request.url.as_str() {
            "https://platform.hootsuite.com/oauth2/token" => {
                assert_eq!(request.method, "POST");
                assert_eq!(auth, "Basic dGVzdC1jbGllbnQ6dGVzdC1jbGllbnQtc2VjcmV0");
                assert_eq!(timeout, Duration::from_secs(15));
                let form: BTreeMap<_, _> = form_urlencoded::parse(&request.body).collect();
                assert_eq!(
                    form,
                    BTreeMap::from([
                        ("grant_type".into(), "refresh_token".into()),
                        ("refresh_token".into(), "test-refresh-token".into())
                    ])
                );
                self.refreshes.fetch_add(1, Ordering::Relaxed);
                br#"{"access_token":"renewed-access-token","refresh_token":"rotated-refresh-token","token_type":"Bearer","expires_in":3600}"#.as_slice()
            }
            "https://platform.hootsuite.com/v1/socialProfiles" => {
                assert_eq!(request.method, "GET");
                assert_eq!(auth, "Bearer renewed-access-token");
                self.reads.fetch_add(1, Ordering::Relaxed);
                br#"{"data":[{"id":"1","type":"FACEBOOK","socialNetworkUsername":"example"}]}"#
                    .as_slice()
            }
            _ => panic!("unexpected Hootsuite endpoint"),
        };
        Ok(ProviderHttpResponse::new(
            200,
            ResponseHeaders::new(vec![("Content-Type".into(), "application/json".into())]),
            Box::new(Cursor::new(response)),
        ))
    }
}

#[test]
fn refreshes_expired_project_credentials_and_reuses_rotated_material() {
    let mut storage = tempfile::NamedTempFile::new().unwrap();
    let local_doc = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"hootsuite","connectionName":"hootsuite","provider":"hootsuite",
        "modulePath":"github.com/superdurable/dex-connectors-library/connectors/hootsuite/go",
        "authMethodId":"oauth2","credentialExpiresAt":"2019-01-01T00:00:00Z","configuration":{},
        "credentials":{"oauth_client_id":"test-client","oauth_client_secret":"test-client-secret",
           "access_token":"expired-access-token","refresh_token":"test-refresh-token"}
    }]});
    storage
        .write_all(&serde_json::to_vec(&local_doc).unwrap())
        .unwrap();
    let project = load_dex_web_project(storage.path()).unwrap();
    let recorder = Arc::new(ExchangeRecorder::default());
    let transport =
        ProviderHttpClient::with_transport(recorder.clone(), Duration::from_secs(15)).unwrap();
    let client = Arc::new(
        Client::with_http_client(
            "https://platform.hootsuite.com",
            1 << 20,
            Arc::new(project_credentials(&project, "hootsuite").unwrap()),
            transport,
        )
        .unwrap(),
    );
    for id in [
        "00000000-0000-4000-8000-000000000001",
        "00000000-0000-4000-8000-000000000002",
    ] {
        let call = Call::new(
            CallId::new(id),
            ConnectionRef::new("hootsuite", "hootsuite"),
            OperationRef::new("hootsuite", "listSocialProfiles"),
        )
        .unwrap();
        let result = client
            .list_social_profiles()
            .invoke(&call, &ListSocialProfilesInput {});
        let QueryAttempt::Branch { branch, value, .. } = result else {
            panic!("Hootsuite did not return a page")
        };
        assert_eq!(branch, "listed");
        assert_eq!(value.profiles[0].id, "1");
    }
    let persisted: Value = serde_json::from_slice(&std::fs::read(storage.path()).unwrap()).unwrap();
    assert_eq!(
        persisted["connections"][0]["credentials"]["refresh_token"],
        "rotated-refresh-token"
    );
    assert_eq!(recorder.refreshes.load(Ordering::Relaxed), 1);
    assert_eq!(recorder.reads.load(Ordering::Relaxed), 2);
}
