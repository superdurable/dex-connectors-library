// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_coda::{
    Client, ListRowsInput, ListRowsOperation, ListRowsOutput, new_list_rows_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "coda";

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Return the listRows result."
struct ReturnListRowsOutput;

impl Step for ReturnListRowsOutput {
    type Input = QueryResult<Option<ListRowsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListRowsFlow {
    query: QueryStep<ListRowsInput, ListRowsOperation>,
    complete: ReturnListRowsOutput,
}

impl ListRowsFlow {
    fn new(operation: ListRowsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnListRowsOutput;
        let config = QueryStepConfig::new(
            "ListRows",
            StepAnnotations::new("coda", "Coda", "Read one page of table rows."),
            operation,
            ConnectionRef::new("coda", CONNECTION_NAME),
            |input: &ListRowsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_rows_step(config)?,
            complete,
        })
    }
}

impl Flow for ListRowsFlow {
    type StartInput = ListRowsInput;

    fn flow_type(&self) -> &'static str {
        "RustCodaListRows"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListRowsFlow::new(client.list_rows())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listRows")?;
    let client = fixture.client()?;
    let result: ListRowsOutput = support::read_once(
        || ListRowsFlow::new(client.list_rows()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
