// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_basecamp::{
    GetScheduleEntryInput, GetScheduleEntryOperation, ResourceQueries, ScheduleEntry,
    new_get_schedule_entry_step,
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
struct ReturnScheduleEntry;

impl Step for ReturnScheduleEntry {
    type Input = QueryResult<Option<ScheduleEntry>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetScheduleEntryFlow {
    query: QueryStep<GetScheduleEntryInput, GetScheduleEntryOperation>,
    complete: ReturnScheduleEntry,
}

impl GetScheduleEntryFlow {
    fn new(operation: GetScheduleEntryOperation) -> Result<Self, ValidationError> {
        let complete = ReturnScheduleEntry;
        let config = QueryStepConfig::new(
            "GetScheduleEntry",
            StepAnnotations::new(
                "basecamp-resources",
                "Basecamp resources",
                "Read the selected schedule entry.",
            ),
            operation,
            ConnectionRef::new("basecamp", CONNECTION_NAME),
            |input: &GetScheduleEntryInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_schedule_entry_step(config)?,
            complete,
        })
    }
}

impl Flow for GetScheduleEntryFlow {
    type StartInput = GetScheduleEntryInput;

    fn flow_type(&self) -> &'static str {
        "RustBasecampGetScheduleEntry"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = ResourceQueries::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetScheduleEntryFlow::new(queries.get_schedule_entry())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getScheduleEntry-success")?;
    let queries = provider.client()?;
    let result: ScheduleEntry = support::read_once(
        || GetScheduleEntryFlow::new(queries.get_schedule_entry()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
