// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_github::{Client, ListPullRequestFilesInput, ListPullRequestFilesOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "github-repository-changes";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListPullRequestFilesRequest {
    owner: String,
    repository: String,
    page: Option<i64>,
    page_size: Option<i64>,
    number: i64,
}

// dex:group group-id:github group-label:"GitHub"
// dex:explanation text:"Read changed files for the selected pull request."
struct ListPullRequestFilesStep {
    operation: ListPullRequestFilesOperation,
}

impl Step for ListPullRequestFilesStep {
    type Input = ListPullRequestFilesRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("github", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &ListPullRequestFilesInput {
                owner: input.owner,
                repository: input.repository,
                page: input.page.unwrap_or_default(),
                page_size: input.page_size.unwrap_or_default(),
                number: input.number,
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "listed" {
            return Ok(StepDecision::force_fail(format!(
                "GitHub read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListPullRequestFilesFlow {
    read: ListPullRequestFilesStep,
}

impl Flow for ListPullRequestFilesFlow {
    type StartInput = ListPullRequestFilesRequest;

    fn flow_type(&self) -> &'static str {
        "RustGitHubListPullRequestFiles"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListPullRequestFilesFlow {
        read: ListPullRequestFilesStep {
            operation: client.list_pull_request_files(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_github::PullRequestFilePage;
    let fixture = support::fixture::RecordedProvider::new("listPullRequestFiles-success")?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: PullRequestFilePage = support::run_flow_once(
        || {
            Ok(ListPullRequestFilesFlow {
                read: ListPullRequestFilesStep {
                    operation: client.list_pull_request_files(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
