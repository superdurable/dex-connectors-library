// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_todo::{
    Client, ListLinkedResourcesInput, ListLinkedResourcesOperation,
};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "microsoft-todo";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListLinkedResourcesRequest {
    list_id: String,
    task_id: String,
}

// dex:group group-id:microsoft-todo group-label:"Microsoft To Do"
// dex:explanation text:"List linked resources on the selected To Do task."
struct TodoQuery {
    operation: ListLinkedResourcesOperation,
}

impl Step for TodoQuery {
    type Input = ListLinkedResourcesRequest;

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
            &ListLinkedResourcesInput {
                list_id: input.list_id,
                task_id: input.task_id,
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "listed" {
            return Ok(StepDecision::force_fail(format!(
                "Microsoft To Do read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListLinkedResourcesFlow {
    read: TodoQuery,
}

impl Flow for ListLinkedResourcesFlow {
    type StartInput = ListLinkedResourcesRequest;

    fn flow_type(&self) -> &'static str {
        "RustMicrosoftTodoListLinkedResources"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListLinkedResourcesFlow {
        read: TodoQuery {
            operation: client.list_linked_resources(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_todo::LinkedResourcesPage;
    let fixture = support::fixture::RecordedProvider::new("listLinkedResources-listed")?;
    let client = fixture.client()?;
    let result: LinkedResourcesPage = support::run_flow_once(
        || {
            Ok(ListLinkedResourcesFlow {
                read: TodoQuery {
                    operation: client.list_linked_resources(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
