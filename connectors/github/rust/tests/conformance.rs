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

#[path = "support/mutation_attempts.rs"]
mod mutation_attempts;

const API_BASE: &str = "http://127.0.0.1:12345";

#[test]
fn replay_go_operations() {
    let checked = std::cell::Cell::new(0);
    http_query_operations::replay("github", API_BASE, |scenario| {
        // The GitHub Projects operations are Go and TypeScript only.
        if matches!(
            scenario.operation_id,
            "addProjectItem" | "setProjectItemField" | "listProjectItems"
        ) {
            return;
        }
        let access_token = if scenario.name == "getAuthenticatedProfile-defect" {
            ""
        } else {
            "manifest-access-token"
        };
        let credentials = Credentials {
            auth_method: if scenario.name.ends_with("-projects-method") {
                "github-oauth-projects".into()
            } else if scenario.name.ends_with("-repository-method")
                || (matches!(
                    scenario.operation_id,
                    "setIssueState" | "replaceIssueLabels" | "createIssue" | "createIssueComment"
                ) && !scenario.name.ends_with("-public-method"))
            {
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
        let config = Config {
            base_url: API_BASE.into(),
            max_response_bytes: if scenario.name.ends_with("-oversized") {
                100
            } else {
                0
            },
            ..Config::default()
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
            "setIssueState" => mutation_attempts::replay(
                client.set_issue_state(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "replaceIssueLabels" => mutation_attempts::replay(
                client.replace_issue_labels(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "createIssue" => mutation_attempts::replay(
                client.create_issue(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            "createIssueComment" => mutation_attempts::replay(
                client.create_issue_comment(),
                &scenario.call,
                scenario.document,
                || scenario.request_counts(),
                http_query_operations::same_json_value,
            ),
            operation => unreachable!("unexpected GitHub query {operation}"),
        }
        checked.set(checked.get() + 1);
    });
    assert!(checked.into_inner() >= 208);
}
