// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_notion::{Client, GetPageInput, GetPageOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "notion-workspace";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct GetPageRequest {
    page_id: String,
    skip_content: Option<bool>,
    max_blocks: Option<i64>,
    max_text_characters: Option<i64>,
}

// dex:group group-id:notion group-label:"Notion"
// dex:explanation text:"Read a Notion page and render its top-level blocks within the requested bounds."
struct GetPageStep {
    operation: GetPageOperation,
}

impl Step for GetPageStep {
    type Input = GetPageRequest;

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
            &GetPageInput {
                page_id: input.page_id,
                skip_content: input.skip_content.unwrap_or_default(),
                max_blocks: input.max_blocks.unwrap_or_default(),
                max_text_characters: input.max_text_characters.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "found" {
            return Ok(StepDecision::force_fail(format!(
                "Notion read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetPageFlow {
    read: GetPageStep,
}

impl Flow for GetPageFlow {
    type StartInput = GetPageRequest;

    fn flow_type(&self) -> &'static str {
        "RustNotionGetPage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPageFlow {
        read: GetPageStep {
            operation: client.get_page(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_notion::GetPageOutput;
    let fixture = support::fixture::RecordedProvider::new("getPage-content", 0)?;
    let client = fixture.client(CONNECTION_NAME)?;
    let result: GetPageOutput = support::run_flow_once(
        || {
            Ok(GetPageFlow {
                read: GetPageStep {
                    operation: client.get_page(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
