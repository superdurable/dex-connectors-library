// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[allow(dead_code)]
mod support;

use dex_connector_atlassian_jira::{Client, TransitionIssueInput, TransitionIssueOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Mutation, StepAttempt, dex_retry_error, run_step_mutation,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "jira";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct MoveIssueInput {
    issue_id_or_key: String,
    transition_id: Option<String>,
    transition_name: Option<String>,
    destination_status_name: Option<String>,
    resolution_name: Option<String>,
}

// dex:group group-id:jira-issues group-label:"Jira issues"
// dex:explanation text:"Move the issue and resume the same workflow transition across retries."
struct MoveIssue {
    operation: TransitionIssueOperation,
}

impl Step for MoveIssue {
    type Input = MoveIssueInput;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
            &TransitionIssueInput {
                issue_id_or_key: input.issue_id_or_key,
                transition_id: input.transition_id.unwrap_or_default(),
                transition_name: input.transition_name.unwrap_or_default(),
                destination_status_name: input.destination_status_name.unwrap_or_default(),
                resolution_name: input.resolution_name.unwrap_or_default(),
            },
            None,
        )
        .into_result()
        .map_err(|error| dex_retry_error(&error))?;
        if result.branch != "transitioned" {
            return Ok(StepDecision::force_fail(format!(
                "Jira transition selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct TransitionIssueFlow {
    move_issue: MoveIssue,
}

impl Flow for TransitionIssueFlow {
    type StartInput = MoveIssueInput;

    fn flow_type(&self) -> &'static str {
        "RustJiraTransitionIssue"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.move_issue)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(TransitionIssueFlow {
        move_issue: MoveIssue {
            operation: client.transition_issue(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn resumes_a_recorded_transition_across_dex_attempts() -> Result<(), Box<dyn Error>> {
    replay_after_unknown_post("transition_retry_in_recorded_destination_sends_nothing")?;
    replay_after_unknown_post("transition_retry_in_source_resends_recorded_transition")
}

#[cfg(test)]
fn replay_after_unknown_post(retry_scenario: &str) -> Result<(), Box<dyn Error>> {
    use dex_connector_atlassian_jira::TransitionIssueOutput;
    use serde_json::json;
    use support::fixture::RecordedProvider;

    let starting = RecordedProvider::scenario("transition_transitioned")?;
    let resumed = RecordedProvider::scenario(retry_scenario)?;
    let mut unconfirmed_post = starting["exchanges"][1].clone();
    unconfirmed_post["requestBody"] = json!({"transition":{"id":"11"}});
    unconfirmed_post["status"] = json!(500);
    let mut exchanges = vec![
        RecordedProvider::site_lookup(),
        starting["exchanges"][0].clone(),
        unconfirmed_post,
        RecordedProvider::site_lookup(),
    ];
    exchanges.extend(resumed["exchanges"].as_array().unwrap().iter().cloned());
    let fixture = RecordedProvider::from_exchanges(resumed, exchanges)?;
    let client = fixture.client()?;
    let result: TransitionIssueOutput = support::read_once(
        || {
            Ok(TransitionIssueFlow {
                move_issue: MoveIssue {
                    operation: client.transition_issue(),
                },
            })
        },
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
