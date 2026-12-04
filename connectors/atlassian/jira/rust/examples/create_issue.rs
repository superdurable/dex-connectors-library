// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

#[allow(dead_code)]
mod support;

use dex_connector_atlassian_jira::{Client, CreateIssueInput, CreateIssueOperation};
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
struct IssueRequest {
    project_key: String,
    issue_type_name: String,
    summary: String,
    #[serde(default)]
    description: String,
    #[serde(default)]
    labels: Vec<String>,
    #[serde(default)]
    assignee_account_id: String,
}

// dex:group group-id:jira-issues group-label:"Jira issues"
// dex:explanation text:"Create an issue in a Jira project and check its Call ID property after an unknown outcome."
struct WriteIssue {
    operation: CreateIssueOperation,
}

impl Step for WriteIssue {
    type Input = IssueRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
            &CreateIssueInput {
                project_key: input.project_key,
                issue_type_name: input.issue_type_name,
                summary: input.summary,
                description: input.description,
                labels: input.labels,
                assignee_account_id: input.assignee_account_id,
                ..Default::default()
            },
            None,
        )
        .into_result()
        .map_err(|retry| dex_retry_error(&retry))?;
        if result.branch == "created" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "Jira issue creation selected {}",
            result.branch
        )))
    }
}

struct CreateIssueFlow {
    write: WriteIssue,
}

impl Flow for CreateIssueFlow {
    type StartInput = IssueRequest;

    fn flow_type(&self) -> &'static str {
        "RustJiraCreateIssue"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateIssueFlow {
        write: WriteIssue {
            operation: client.create_issue(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn recovers_an_accepted_issue_by_its_checkpointed_id() -> Result<(), Box<dyn Error>> {
    use dex_connector_atlassian_jira::CreateIssueOutput;
    use serde_json::json;
    use support::fixture::{CALL_PROPERTY_PLACEHOLDER, RecordedProvider};

    let success = RecordedProvider::scenario("create_created")?;
    let result = &success["expected"]["output"];
    let mut accepted = success["exchanges"][0].clone();
    accepted["requestBody"]["properties"][0]["value"] = CALL_PROPERTY_PLACEHOLDER.into();
    accepted["body"] = json!({"id": result["issueId"], "key": null})
        .to_string()
        .into();
    let issue_path = format!("/issue/{}", result["issueId"].as_str().unwrap());
    let headers =
        json!({"Accept": ["application/json"], "Authorization": ["Bearer jira-access-token"]});
    let found_issue = json!({
        "method": "GET", "path": issue_path, "status": 200, "requestHeaders": headers,
        "query": {"fields": ["summary"], "properties": ["dex.connector.call"]},
        "body": json!({
            "id": result["issueId"], "key": result["issueKey"],
            "fields": {"summary": result["summary"]}
        }).to_string()
    });
    let mut unavailable = found_issue.clone();
    unavailable["status"] = 503.into();
    unavailable["body"] = "".into();
    let found_property = json!({
        "method": "GET", "path": format!("{issue_path}/properties/dex.connector.call"),
        "status": 200, "requestHeaders": headers,
        "body": json!({"key": "dex.connector.call", "value": CALL_PROPERTY_PLACEHOLDER}).to_string()
    });
    let fixture = RecordedProvider::from_exchanges(
        success,
        vec![
            RecordedProvider::site_lookup(),
            accepted,
            unavailable,
            RecordedProvider::site_lookup(),
            found_issue,
            found_property,
        ],
    )?;
    let client = fixture.client()?;
    let issue: CreateIssueOutput = support::read_once(
        || {
            Ok(CreateIssueFlow {
                write: WriteIssue {
                    operation: client.create_issue(),
                },
            })
        },
        fixture.input(),
    )?;
    fixture.verify(issue);
    Ok(())
}
