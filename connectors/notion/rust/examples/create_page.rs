// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_notion::{
    Client, CreatePageInput, CreatePageOperation, PropertyValue, TITLE_PROPERTY_ID,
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
struct CreatePageRequest {
    data_source_id: Option<String>,
    database_id: Option<String>,
    title: String,
    title_property: Option<String>,
    body_text: Option<String>,
}

// dex:group group-id:notion group-label:"Notion"
// dex:explanation text:"Create a Notion database row with a durable send cap and confirm a returned page ID."
struct CreatePageStep {
    operation: CreatePageOperation,
}

impl Step for CreatePageStep {
    type Input = CreatePageRequest;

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
            &CreatePageInput {
                data_source_id: input.data_source_id.unwrap_or_default(),
                database_id: input.database_id.unwrap_or_default(),
                properties: BTreeMap::from([(property, PropertyValue::title(input.title))]),
                body_text: input.body_text.unwrap_or_default(),
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "created" {
            return Ok(StepDecision::force_fail(format!(
                "Notion creation selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreatePageFlow {
    create: CreatePageStep,
}

impl Flow for CreatePageFlow {
    type StartInput = CreatePageRequest;

    fn flow_type(&self) -> &'static str {
        "RustNotionCreatePage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreatePageFlow {
        create: CreatePageStep {
            operation: client.create_page(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_readback_with_checkpointed_id_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_notion::CreatePageOutput;
    let fixture = support::fixture::RecordedProvider::new("createPage-committed", 1)?;
    let client = fixture.client(CONNECTION_NAME)?;
    let input: CreatePageInput = serde_json::from_value(fixture.input.clone())?;
    let (property, value) = input.properties.into_iter().next().expect("recorded title");
    let result: CreatePageOutput = support::run_flow_once(
        || {
            Ok(CreatePageFlow {
                create: CreatePageStep {
                    operation: client.create_page(),
                },
            })
        },
        CreatePageRequest {
            data_source_id: Some(input.data_source_id),
            database_id: None,
            title: value.text,
            title_property: Some(property),
            body_text: Some(input.body_text),
        },
    )?;
    let mut expected = fixture.expected.clone();
    assert_eq!(
        expected
            .as_object_mut()
            .unwrap()
            .remove("confirmedAfterTimeout"),
        Some(true.into())
    );
    assert_eq!(serde_json::to_value(result)?, expected);
    fixture.verify();
    Ok(())
}
