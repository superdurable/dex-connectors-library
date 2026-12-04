// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_notion::{
    Client, PropertyValue, TITLE_PROPERTY_ID, UpdatePagePropertiesInput,
    UpdatePagePropertiesOperation,
};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Mutation, StepAttempt, dex_retry_error, run_step_mutation,
};
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "notion-workspace";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct UpdatePageRequest {
    page_id: String,
    title: String,
    title_property: Option<String>,
}

// dex:group group-id:notion group-label:"Notion"
// dex:explanation text:"Set the page title to an absolute value so a retry sends the same update."
struct UpdatePageStep {
    operation: UpdatePagePropertiesOperation,
}

impl Step for UpdatePageStep {
    type Input = UpdatePageRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let property = input
            .title_property
            .unwrap_or_else(|| TITLE_PROPERTY_ID.into());
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("notion", CONNECTION_NAME),
            &UpdatePagePropertiesInput {
                page_id: input.page_id,
                properties: BTreeMap::from([(property, PropertyValue::title(input.title))]),
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "updated" {
            return Ok(StepDecision::force_fail(format!(
                "Notion update selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdatePageFlow {
    update: UpdatePageStep,
}

impl Flow for UpdatePageFlow {
    type StartInput = UpdatePageRequest;

    fn flow_type(&self) -> &'static str {
        "RustNotionUpdatePageProperties"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.update)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdatePageFlow {
        update: UpdatePageStep {
            operation: client.update_page_properties(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn repeats_the_same_patch_after_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_notion::UpdatePagePropertiesOutput;
    let fixture = support::fixture::RecordedProvider::new("updated", 0)?;
    let client = fixture.client(CONNECTION_NAME)?;
    let input: UpdatePagePropertiesInput = serde_json::from_value(fixture.input.clone())?;
    let (property, value) = input
        .properties
        .into_iter()
        .next()
        .expect("recorded title property");
    let result: UpdatePagePropertiesOutput = support::run_flow_once(
        || {
            Ok(UpdatePageFlow {
                update: UpdatePageStep {
                    operation: client.update_page_properties(),
                },
            })
        },
        UpdatePageRequest {
            page_id: input.page_id,
            title: value.text,
            title_property: Some(property),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
