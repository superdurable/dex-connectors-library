// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_github::{Client, ListIssuesInput, ListIssuesOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Query, Rfc3339NanoTimestamp, StepAttempt, dex_retry_error, run_query,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "github-repository-issues";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListIssuesRequest {
    owner: String,
    repository: String,
    page: Option<i64>,
    page_size: Option<i64>,
    state: Option<String>,
    labels: Option<Vec<String>>,
    creator: Option<String>,
    updated_since: Option<String>,
    max_body_characters: Option<i64>,
}

// dex:group group-id:github group-label:"GitHub"
// dex:explanation text:"Read repository issues with optional state, label, creator, and update filters."
struct ListIssuesStep {
    operation: ListIssuesOperation,
}

impl Step for ListIssuesStep {
    type Input = ListIssuesRequest;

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
            &ListIssuesInput {
                owner: input.owner,
                repository: input.repository,
                page: input.page.unwrap_or_default(),
                page_size: input.page_size.unwrap_or_default(),
                state: input.state.unwrap_or_default(),
                labels: input.labels.unwrap_or_default(),
                creator: input.creator.unwrap_or_default(),
                updated_since: input
                    .updated_since
                    .as_deref()
                    .map(Rfc3339NanoTimestamp::from_wire)
                    .transpose()
                    .map_err(HandlerError::from_error)?,
                max_body_characters: input.max_body_characters.unwrap_or_default(),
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

struct ListIssuesFlow {
    read: ListIssuesStep,
}

impl Flow for ListIssuesFlow {
    type StartInput = ListIssuesRequest;

    fn flow_type(&self) -> &'static str {
        "RustGitHubListIssues"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListIssuesFlow {
        read: ListIssuesStep {
            operation: client.list_issues(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_github::IssuePage;
    for scenario in ["listIssues-listed", "listIssues-listed-repository-method"] {
        let fixture = support::fixture::RecordedProvider::new(scenario)?;
        let client = fixture.client(CONNECTION_NAME)?;
        let result: IssuePage = support::run_flow_once(
            || {
                Ok(ListIssuesFlow {
                    read: ListIssuesStep {
                        operation: client.list_issues(),
                    },
                })
            },
            serde_json::from_value(fixture.input.clone())?,
        )?;
        assert_eq!(serde_json::to_value(result)?, fixture.expected);
        fixture.verify();
    }
    Ok(())
}
