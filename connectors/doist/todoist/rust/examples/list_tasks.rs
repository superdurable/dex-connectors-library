// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doist_todoist::{
    Client, ListTasksInput, ListTasksOperation, TaskPage, new_list_tasks_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "todoist";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListTasksRequest {
    #[serde(default)]
    cursor: String,
    #[serde(default)]
    project_id: String,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:list-tasks group-label:"ListTasks"
// dex:explanation text:"Complete the Flow with the selected Todoist result."
struct CompleteListTasks;

impl Step for CompleteListTasks {
    type Input = QueryResult<Option<TaskPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:todoist group-label:"Todoist"
// dex:explanation text:"Map the caller's selection to the Todoist query."
struct PrepareListTasks {
    query: Arc<QueryStep<ListTasksInput, ListTasksOperation>>,
}
impl Step for PrepareListTasks {
    type Input = ListTasksRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListTasksInput {
            cursor: input.cursor,
            project_id: input.project_id,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListTasksInput, ListTasksOperation>,
        >(&self.query, filters))
    }
}

struct ListTasksFlow {
    start: PrepareListTasks,
    query: Arc<QueryStep<ListTasksInput, ListTasksOperation>>,
    complete: CompleteListTasks,
}

impl ListTasksFlow {
    fn new(operation: ListTasksOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListTasks;
        let config = QueryStepConfig::new(
            "ListTasks",
            StepAnnotations::new(
                "list-tasks",
                "ListTasks",
                "List one page of visible Todoist tasks.",
            ),
            operation,
            ConnectionRef::new("todoist", CONNECTION_NAME),
            |input: &ListTasksInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_tasks_step(config)?);
        Ok(Self {
            start: PrepareListTasks {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListTasksFlow {
    type StartInput = ListTasksRequest;

    fn flow_type(&self) -> &'static str {
        "RustTodoistListTasks"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListTasksInput, ListTasksOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTasksFlow::new(client.list_tasks())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("listTasks-success"));
    let client = fixture.client()?;
    let result: TaskPage = support::read_once(
        || ListTasksFlow::new(client.list_tasks()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
