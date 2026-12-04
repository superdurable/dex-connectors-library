// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_notion::{Client, SearchInput, SearchOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "notion-workspace";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct SearchRequest {
    query: Option<String>,
    object_type: Option<String>,
    sort_direction: Option<String>,
    page_size: Option<i64>,
    start_cursor: Option<String>,
}

// dex:group group-id:notion group-label:"Notion"
// dex:explanation text:"Search titles of the Notion pages and data sources shared with this connection."
struct SearchStep {
    operation: SearchOperation,
}

impl Step for SearchStep {
    type Input = SearchRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("notion", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &SearchInput {
                query: input.query.unwrap_or_default(),
                object_type: input.object_type.unwrap_or_default(),
                sort_direction: input.sort_direction.unwrap_or_default(),
                page_size: input.page_size.unwrap_or_default(),
                start_cursor: input.start_cursor.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "searched" {
            return Ok(StepDecision::force_fail(format!(
                "Notion read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchFlow {
    read: SearchStep,
}

impl Flow for SearchFlow {
    type StartInput = SearchRequest;

    fn flow_type(&self) -> &'static str {
        "RustNotionSearch"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchFlow {
        read: SearchStep {
            operation: client.search(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_notion::SearchOutput;
    let fixture = support::fixture::RecordedProvider::new("search-success", 0)?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: SearchOutput = support::run_flow_once(
        || {
            Ok(SearchFlow {
                read: SearchStep {
                    operation: client.search(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
