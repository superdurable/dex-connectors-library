// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_coda::{Client, GetTableInput, GetTableOperation, Table, new_get_table_step};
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
// dex:explanation text:"Return the getTable result."
struct ReturnTable;

impl Step for ReturnTable {
    type Input = QueryResult<Option<Table>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTableFlow {
    query: QueryStep<GetTableInput, GetTableOperation>,
    complete: ReturnTable,
}

impl GetTableFlow {
    fn new(operation: GetTableOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTable;
        let config = QueryStepConfig::new(
            "GetTable",
            StepAnnotations::new("coda", "Coda", "Read one table identity."),
            operation,
            ConnectionRef::new("coda", CONNECTION_NAME),
            |input: &GetTableInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_table_step(config)?,
            complete,
        })
    }
}

impl Flow for GetTableFlow {
    type StartInput = GetTableInput;

    fn flow_type(&self) -> &'static str {
        "RustCodaGetTable"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTableFlow::new(client.get_table())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getTable")?;
    let client = fixture.client()?;
    let result: Table = support::read_once(
        || GetTableFlow::new(client.get_table()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
