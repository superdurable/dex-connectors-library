// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_github::{Client, Config, Credentials};
use dex_connectors_sdk::{
    Call, CredentialError, CredentialProvider, CredentialRefreshDriver, SecretString,
    StaticCredentialProvider,
};
use std::{
    collections::HashMap,
    sync::Arc,
    time::{Duration, SystemTime},
};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

struct ReplacedCredentials(Credentials);

impl CredentialProvider<Credentials> for ReplacedCredentials {
    fn resolve(&self, _: &Call<'_>) -> Result<Credentials, CredentialError> {
        let mut credentials = self.0.clone();
        credentials.access_token = SecretString::new("rejected-token");
        Ok(credentials)
    }

    fn supports_refresh_after_rejection(&self) -> bool {
        true
    }

    fn resolve_after_rejection(
        &self,
        _: &Call<'_>,
        _: &dyn CredentialRefreshDriver<Credentials>,
    ) -> Result<Credentials, CredentialError> {
        let mut credentials = self.0.clone();
        credentials.access_token = SecretString::new("replacement-token");
        Ok(credentials)
    }
}

#[test]
fn replay_go_queries() {
    let checked = std::cell::Cell::new(0);
    http_query_operations::replay("github", "https://api.github.com", |scenario| {
        if !matches!(
            scenario.operation_id,
            "getAuthenticatedProfile"
                | "listPublicRepositories"
                | "listReleases"
                | "listMergedPullRequests"
                | "listPullRequestFiles"
                | "listCommits"
                | "listIssues"
        ) {
            return;
        }
        let access_token = if scenario.name == "getAuthenticatedProfile-defect" {
            ""
        } else {
            "manifest-access-token"
        };
        let credentials = Credentials {
            auth_method: if scenario.name.ends_with("-repository-method") {
                "github-oauth-repository".into()
            } else {
                "github-oauth".into()
            },
            access_token: SecretString::new(access_token),
            oauth_client_id: "manifest-client-id".into(),
            oauth_client_secret: SecretString::new("manifest-client-secret"),
            refresh_token: SecretString::new(""),
        };
        let provider: Arc<dyn CredentialProvider<Credentials>> =
            if scenario.name.ends_with("-refresh-after-rejection") {
                Arc::new(ReplacedCredentials(credentials))
            } else {
                Arc::new(StaticCredentialProvider::new(HashMap::from([(
                    scenario.connection.clone(),
                    credentials,
                )])))
            };
        let config = if scenario.name.ends_with("-oversized") {
            Config {
                max_response_bytes: 100,
                ..Config::default()
            }
        } else {
            Config::default()
        };
        let client = Arc::new(
            Client::with_http_clients(
                config,
                provider,
                scenario.http.clone(),
                scenario.http.clone(),
                || SystemTime::UNIX_EPOCH + Duration::from_secs(1_767_323_045),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getAuthenticatedProfile" => scenario.check(client.get_authenticated_profile()),
            "listPublicRepositories" => scenario.check(client.list_public_repositories()),
            "listReleases" => scenario.check(client.list_releases()),
            "listMergedPullRequests" => scenario.check(client.list_merged_pull_requests()),
            "listPullRequestFiles" => scenario.check(client.list_pull_request_files()),
            "listCommits" => scenario.check(client.list_commits()),
            "listIssues" => scenario.check(client.list_issues()),
            operation => unreachable!("unexpected GitHub query {operation}"),
        }
        checked.set(checked.get() + 1);
    });
    assert!(checked.into_inner() >= 117);
}
