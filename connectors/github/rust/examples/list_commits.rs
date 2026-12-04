// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_github::{Client, ListCommitsInput, ListCommitsOperation};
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
struct ListCommitsRequest {
    owner: String,
    repository: String,
    page: Option<i64>,
    page_size: Option<i64>,
    since: String,
    until: String,
    path: Option<String>,
    #[serde(rename = "ref")]
    reference: Option<String>,
}

// dex:group group-id:github group-label:"GitHub"
// dex:explanation text:"Read commits for the repository and time window."
struct ListCommitsStep {
    operation: ListCommitsOperation,
}

impl Step for ListCommitsStep {
    type Input = ListCommitsRequest;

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
            &ListCommitsInput {
                owner: input.owner,
                repository: input.repository,
                page: input.page.unwrap_or_default(),
                page_size: input.page_size.unwrap_or_default(),
                since: Rfc3339NanoTimestamp::from_wire(&input.since)
                    .map_err(HandlerError::from_error)?,
                until: Rfc3339NanoTimestamp::from_wire(&input.until)
                    .map_err(HandlerError::from_error)?,
                path: input.path.unwrap_or_default(),
                reference: input.reference.unwrap_or_default(),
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

struct ListCommitsFlow {
    read: ListCommitsStep,
}

impl Flow for ListCommitsFlow {
    type StartInput = ListCommitsRequest;

    fn flow_type(&self) -> &'static str {
        "RustGitHubListCommits"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCommitsFlow {
        read: ListCommitsStep {
            operation: client.list_commits(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_github::CommitPage;
    let fixture = support::fixture::RecordedProvider::new("listCommits-success")?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: CommitPage = support::run_flow_once(
        || {
            Ok(ListCommitsFlow {
                read: ListCommitsStep {
                    operation: client.list_commits(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
