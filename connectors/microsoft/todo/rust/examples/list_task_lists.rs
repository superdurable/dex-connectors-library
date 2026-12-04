// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_todo::{Client, ListTaskListsInput, ListTaskListsOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "microsoft-todo";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ListTaskListsRequest {}

// dex:group group-id:microsoft-todo group-label:"Microsoft To Do"
// dex:explanation text:"List the To Do task lists for this account."
struct TodoQuery {
    operation: ListTaskListsOperation,
}

impl Step for TodoQuery {
    type Input = ListTaskListsRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, _input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("microsoft", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(&self.operation, &call, &ListTaskListsInput {})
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

struct ListTaskListsFlow {
    read: TodoQuery,
}

impl Flow for ListTaskListsFlow {
    type StartInput = ListTaskListsRequest;

    fn flow_type(&self) -> &'static str {
        "RustMicrosoftTodoListTaskLists"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTaskListsFlow {
        read: TodoQuery {
            operation: client.list_task_lists(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_todo::TaskListsPage;
    let fixture = support::fixture::RecordedProvider::new("listTaskLists-listed")?;
    let client = fixture.client()?;
    let result: TaskListsPage = support::run_flow_once(
        || {
            Ok(ListTaskListsFlow {
                read: TodoQuery {
                    operation: client.list_task_lists(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
