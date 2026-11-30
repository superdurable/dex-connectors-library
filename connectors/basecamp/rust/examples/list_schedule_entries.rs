// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    ListScheduleEntriesInput, ListScheduleEntriesOperation, ResourceQueries, ScheduleEntriesPage,
    new_list_schedule_entries_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "basecamp";

// dex:group group-id:basecamp-resources group-label:"Basecamp resources"
// dex:explanation text:"Return the selected Basecamp resources to the caller."
struct ReturnScheduleEntriesPage;

impl Step for ReturnScheduleEntriesPage {
    type Input = QueryResult<Option<ScheduleEntriesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListScheduleEntriesFlow {
    query: QueryStep<ListScheduleEntriesInput, ListScheduleEntriesOperation>,
    complete: ReturnScheduleEntriesPage,
}

impl ListScheduleEntriesFlow {
    fn new(operation: ListScheduleEntriesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnScheduleEntriesPage;
        let config = QueryStepConfig::new(
            "ListScheduleEntries",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "List entries on the selected schedule.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &ListScheduleEntriesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_schedule_entries_step(config)?,
            complete,
        })
    }
}

impl Flow for ListScheduleEntriesFlow {
    type StartInput = ListScheduleEntriesInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampListScheduleEntries"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(ListScheduleEntriesFlow::new(
        queries.list_schedule_entries(),
    )?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listScheduleEntries-success")?;
    let queries = provider.client()?;
    let result: ScheduleEntriesPage = support::read_once(
        || ListScheduleEntriesFlow::new(queries.list_schedule_entries()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
