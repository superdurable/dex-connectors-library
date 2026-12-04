// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_github::{Client, ListMergedPullRequestsInput, ListMergedPullRequestsOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Query, Rfc3339NanoTimestamp, StepAttempt, dex_retry_error, run_query,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "github-repository-changes";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListMergedPullRequestsRequest {
    owner: String,
    repository: String,
    page: Option<i64>,
    page_size: Option<i64>,
    merged_after: String,
    merged_before: String,
}

// dex:group group-id:github group-label:"GitHub"
// dex:explanation text:"Read merged pull requests for the repository and time window."
struct ListMergedPullRequestsStep {
    operation: ListMergedPullRequestsOperation,
}

impl Step for ListMergedPullRequestsStep {
    type Input = ListMergedPullRequestsRequest;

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
            &ListMergedPullRequestsInput {
                owner: input.owner,
                repository: input.repository,
                page: input.page.unwrap_or_default(),
                page_size: input.page_size.unwrap_or_default(),
                merged_after: Rfc3339NanoTimestamp::from_wire(&input.merged_after)
                    .map_err(HandlerError::from_error)?,
                merged_before: Rfc3339NanoTimestamp::from_wire(&input.merged_before)
                    .map_err(HandlerError::from_error)?,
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

struct ListMergedPullRequestsFlow {
    read: ListMergedPullRequestsStep,
}

impl Flow for ListMergedPullRequestsFlow {
    type StartInput = ListMergedPullRequestsRequest;

    fn flow_type(&self) -> &'static str {
        "RustGitHubListMergedPullRequests"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListMergedPullRequestsFlow {
        read: ListMergedPullRequestsStep {
            operation: client.list_merged_pull_requests(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_github::MergedPullRequestPage;
    let fixture = support::fixture::RecordedProvider::new("listMergedPullRequests-success")?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: MergedPullRequestPage = support::run_flow_once(
        || {
            Ok(ListMergedPullRequestsFlow {
                read: ListMergedPullRequestsStep {
                    operation: client.list_merged_pull_requests(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
