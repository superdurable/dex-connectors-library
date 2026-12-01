// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[allow(dead_code)]
mod support;

use dex_connector_atlassian_jira::{AddCommentInput, AddCommentOperation, Client};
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
struct IssueComment {
    issue_id_or_key: String,
    body: String,
}

// dex:group group-id:jira-issues group-label:"Jira issues"
// dex:explanation text:"Add a plain-text comment and check Jira for an earlier write before resending."
struct WriteComment {
    operation: AddCommentOperation,
}

impl Step for WriteComment {
    type Input = IssueComment;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
            &AddCommentInput {
                issue_id_or_key: input.issue_id_or_key,
                body: input.body,
            },
            None,
        )
        .into_result()
        .map_err(|retry| dex_retry_error(&retry))?;
        if result.branch == "added" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "Jira add comment selected {}",
            result.branch
        )))
    }
}

struct AddCommentFlow {
    write: WriteComment,
}

impl Flow for AddCommentFlow {
    type StartInput = IssueComment;

    fn flow_type(&self) -> &'static str {
        "RustJiraAddComment"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(AddCommentFlow {
        write: WriteComment {
            operation: client.add_comment(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn confirms_across_dex_attempts_without_a_second_post() -> Result<(), Box<dyn Error>> {
    use dex_connector_atlassian_jira::AddCommentOutput;
    use serde_json::{Value, json};
    use support::fixture::{CALL_PROPERTY_PLACEHOLDER, RecordedProvider};

    let success = RecordedProvider::scenario("comment_added")?;
    let unknown = RecordedProvider::scenario("comment_unknown_resends")?;
    let mut post = unknown["exchanges"][0].clone();
    post["requestBody"]["properties"][0]["value"] = CALL_PROPERTY_PLACEHOLDER.into();
    let empty_read = unknown["exchanges"][1].clone();
    let mut found_read = empty_read.clone();
    let mut stored: Value =
        serde_json::from_str(success["exchanges"][0]["body"].as_str().unwrap())?;
    stored["properties"] = post["requestBody"]["properties"].clone();
    found_read["body"] = json!({"comments": [stored]}).to_string().into();
    let fixture = RecordedProvider::from_exchanges(
        success,
        vec![
            RecordedProvider::site_lookup(),
            post,
            empty_read,
            RecordedProvider::site_lookup(),
            found_read,
        ],
    )?;
    let client = fixture.client()?;
    let comment: AddCommentOutput = support::read_once(
        || {
            Ok(AddCommentFlow {
                write: WriteComment {
                    operation: client.add_comment(),
                },
            })
        },
        fixture.input(),
    )?;
    fixture.verify(comment);
    Ok(())
}
