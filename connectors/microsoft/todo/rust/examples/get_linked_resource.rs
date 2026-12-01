// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_todo::{Client, GetLinkedResourceInput, GetLinkedResourceOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "microsoft-todo";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct GetLinkedResourceRequest {
    list_id: String,
    task_id: String,
    resource_id: String,
}

// dex:group group-id:microsoft-todo group-label:"Microsoft To Do"
// dex:explanation text:"Read one linked resource by its Graph IDs."
struct TodoQuery {
    operation: GetLinkedResourceOperation,
}

impl Step for TodoQuery {
    type Input = GetLinkedResourceRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("microsoft", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &GetLinkedResourceInput {
                list_id: input.list_id,
                task_id: input.task_id,
                resource_id: input.resource_id,
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "retrieved" {
            return Ok(StepDecision::force_fail(format!(
                "Microsoft To Do read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetLinkedResourceFlow {
    read: TodoQuery,
}

impl Flow for GetLinkedResourceFlow {
    type StartInput = GetLinkedResourceRequest;

    fn flow_type(&self) -> &'static str {
        "RustMicrosoftTodoGetLinkedResource"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetLinkedResourceFlow {
        read: TodoQuery {
            operation: client.get_linked_resource(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_todo::LinkedResource;
    let fixture = support::fixture::RecordedProvider::new("getLinkedResource-retrieved")?;
    let client = fixture.client()?;
    let result: LinkedResource = support::run_flow_once(
        || {
            Ok(GetLinkedResourceFlow {
                read: TodoQuery {
                    operation: client.get_linked_resource(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
