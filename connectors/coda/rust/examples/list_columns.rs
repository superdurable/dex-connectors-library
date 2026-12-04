// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_coda::{
    Client, ColumnsPage, ListColumnsInput, ListColumnsOperation, new_list_columns_step,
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
// dex:explanation text:"Return the listColumns result."
struct ReturnColumnsPage;

impl Step for ReturnColumnsPage {
    type Input = QueryResult<Option<ColumnsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListColumnsFlow {
    query: QueryStep<ListColumnsInput, ListColumnsOperation>,
    complete: ReturnColumnsPage,
}

impl ListColumnsFlow {
    fn new(operation: ListColumnsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnColumnsPage;
        let config = QueryStepConfig::new(
            "ListColumns",
            StepAnnotations::new("coda", "Coda", "List one page of table columns."),
            operation,
            ConnectionRef::new("coda", CONNECTION_NAME),
            |input: &ListColumnsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_columns_step(config)?,
            complete,
        })
    }
}

impl Flow for ListColumnsFlow {
    type StartInput = ListColumnsInput;

    fn flow_type(&self) -> &'static str {
        "RustCodaListColumns"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListColumnsFlow::new(client.list_columns())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listColumns")?;
    let client = fixture.client()?;
    let result: ColumnsPage = support::read_once(
        || ListColumnsFlow::new(client.list_columns()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
