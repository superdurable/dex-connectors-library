// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_github::{Client, ReplaceIssueLabelsInput, ReplaceIssueLabelsOperation};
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
struct ReplaceIssueLabelsRequest {
    owner: String,
    repository: String,
    issue_number: i64,
    labels: Vec<String>,
}

// dex:group group-id:github group-label:"GitHub"
// dex:explanation text:"Replace the complete label set on the selected GitHub issue."
struct ReplaceIssueLabelsStep {
    operation: ReplaceIssueLabelsOperation,
}

impl Step for ReplaceIssueLabelsStep {
    type Input = ReplaceIssueLabelsRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("github", CONNECTION_NAME),
            &ReplaceIssueLabelsInput {
                owner: input.owner,
                repository: input.repository,
                issue_number: input.issue_number,
                labels: input.labels,
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "replaced" {
            return Ok(StepDecision::force_fail(format!(
                "GitHub mutation selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ReplaceIssueLabelsFlow {
    write: ReplaceIssueLabelsStep,
}

impl Flow for ReplaceIssueLabelsFlow {
    type StartInput = ReplaceIssueLabelsRequest;

    fn flow_type(&self) -> &'static str {
        "RustGitHubReplaceIssueLabels"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ReplaceIssueLabelsFlow {
        write: ReplaceIssueLabelsStep {
            operation: client.replace_issue_labels(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn repeats_the_same_write_after_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_github::ReplacedIssueLabels;
    let fixture = support::fixture::RecordedProvider::new("replaceIssueLabels-replaced")?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: ReplacedIssueLabels = support::run_flow_once(
        || {
            Ok(ReplaceIssueLabelsFlow {
                write: ReplaceIssueLabelsStep {
                    operation: client.replace_issue_labels(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
