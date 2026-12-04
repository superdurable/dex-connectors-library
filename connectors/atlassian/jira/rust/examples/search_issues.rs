// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_jira::{Client, SearchIssuesInput, SearchIssuesOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "jira";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct IssueSearch {
    jql: String,
    #[serde(default)]
    additional_fields: Vec<String>,
    #[serde(default)]
    page_size: i32,
    #[serde(default)]
    next_page_token: String,
}

// dex:group group-id:jira-issues group-label:"Jira issues"
// dex:explanation text:"Read one page of issues matching the JQL and return its continuation token."
struct ReadSearchPage {
    operation: SearchIssuesOperation,
}

impl Step for ReadSearchPage {
    type Input = IssueSearch;

    fn options(&self) -> StepOptions<Self::Input> {
        support::query_options(&self.operation)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let result = support::query(
            &self.operation,
            context,
            CONNECTION_NAME,
            SearchIssuesInput {
                jql: input.jql,
                additional_fields: input.additional_fields,
                page_size: input.page_size,
                next_page_token: input.next_page_token,
                ..SearchIssuesInput::default()
            },
        )?;
        if result.branch == "searched" {
            return Ok(StepDecision::graceful_complete(result.value));
        }
        Ok(StepDecision::force_fail(format!(
            "Jira issue search selected {}",
            result.branch
        )))
    }
}

struct SearchIssuesFlow {
    read: ReadSearchPage,
}

impl Flow for SearchIssuesFlow {
    type StartInput = IssueSearch;

    fn flow_type(&self) -> &'static str {
        "RustJiraSearchIssues"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchIssuesFlow {
        read: ReadSearchPage {
            operation: client.search_issues(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn searches_after_a_transient_failure_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_atlassian_jira::SearchIssuesOutput;

    let fixture = support::fixture::RecordedProvider::new("search_searched")?;
    let client = fixture.client()?;
    let input: SearchIssuesInput = fixture.input();
    let input = IssueSearch {
        jql: input.filter.unwrap().jql()?,
        additional_fields: input.additional_fields,
        page_size: input.page_size,
        next_page_token: input.next_page_token,
    };
    let page: SearchIssuesOutput = support::read_once(
        || {
            Ok(SearchIssuesFlow {
                read: ReadSearchPage {
                    operation: client.search_issues(),
                },
            })
        },
        input,
    )?;
    fixture.verify(page);
    Ok(())
}
