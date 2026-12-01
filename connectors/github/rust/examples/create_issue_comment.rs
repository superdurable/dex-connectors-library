// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_github::{Client, CreateIssueCommentInput, CreateIssueCommentOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Mutation, StepAttempt, dex_retry_error, run_step_mutation,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "github-issue-filing";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct CreateIssueCommentRequest {
    owner: String,
    repository: String,
    issue_number: i64,
    body: String,
}

// dex:group group-id:github group-label:"GitHub"
// dex:explanation text:"Post a GitHub issue comment and look it up before repeating a possible send."
struct CreateIssueCommentStep {
    operation: CreateIssueCommentOperation,
}

impl Step for CreateIssueCommentStep {
    type Input = CreateIssueCommentRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("github", CONNECTION_NAME),
            &CreateIssueCommentInput {
                owner: input.owner,
                repository: input.repository,
                issue_number: input.issue_number,
                body: input.body,
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "created" {
            return Ok(StepDecision::force_fail(format!(
                "GitHub mutation selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateIssueCommentFlow {
    write: CreateIssueCommentStep,
}

impl Flow for CreateIssueCommentFlow {
    type StartInput = CreateIssueCommentRequest;

    fn flow_type(&self) -> &'static str {
        "RustGitHubCreateIssueComment"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateIssueCommentFlow {
        write: CreateIssueCommentStep {
            operation: client.create_issue_comment(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn recovers_the_created_resource_after_retry_without_another_post() -> Result<(), Box<dyn Error>> {
    use dex_connector_github::CreatedIssueComment;
    let fixture =
        support::fixture::RecordedProvider::new("createIssueComment-502-read-back-found")?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: CreatedIssueComment = support::run_flow_once(
        || {
            Ok(CreateIssueCommentFlow {
                write: CreateIssueCommentStep {
                    operation: client.create_issue_comment(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
