// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_jira::{Client, GetIssueInput, GetIssueOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "jira";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct IssueLookup {
    issue_id_or_key: String,
    #[serde(default)]
    additional_fields: Vec<String>,
}

// dex:group group-id:jira-issues group-label:"Jira issues"
// dex:explanation text:"Read one issue by key or ID and return its plain-text description."
struct ReadIssue {
    operation: GetIssueOperation,
}

impl Step for ReadIssue {
    type Input = IssueLookup;

    fn options(&self) -> StepOptions<Self::Input> {
        support::query_options(&self.operation)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let result = support::query(
            &self.operation,
            context,
            CONNECTION_NAME,
            GetIssueInput {
                issue_id_or_key: input.issue_id_or_key,
                additional_fields: input.additional_fields,
            },
        )?;
        if result.branch == "found" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "Jira issue lookup selected {}",
            result.branch
        )))
    }
}

struct GetIssueFlow {
    read: ReadIssue,
}

impl Flow for GetIssueFlow {
    type StartInput = IssueLookup;

    fn flow_type(&self) -> &'static str {
        "RustJiraGetIssue"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetIssueFlow {
        read: ReadIssue {
            operation: client.get_issue(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn reads_after_a_transient_failure_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_atlassian_jira::Issue;

    let fixture = support::fixture::RecordedProvider::new("get_found")?;
    let client = fixture.client()?;
    let issue: Issue = support::read_once(
        || {
            Ok(GetIssueFlow {
                read: ReadIssue {
                    operation: client.get_issue(),
                },
            })
        },
        fixture.input(),
    )?;
    fixture.verify(issue);
    Ok(())
}
