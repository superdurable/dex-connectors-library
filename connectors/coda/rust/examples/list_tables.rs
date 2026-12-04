// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_coda::{
    Client, ListTablesInput, ListTablesOperation, TablesPage, new_list_tables_step,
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
// dex:explanation text:"Return the listTables result."
struct ReturnTablesPage;

impl Step for ReturnTablesPage {
    type Input = QueryResult<Option<TablesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListTablesFlow {
    query: QueryStep<ListTablesInput, ListTablesOperation>,
    complete: ReturnTablesPage,
}

impl ListTablesFlow {
    fn new(operation: ListTablesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTablesPage;
        let config = QueryStepConfig::new(
            "ListTables",
            StepAnnotations::new("coda", "Coda", "List one page of tables in a document."),
            operation,
            ConnectionRef::new("coda", CONNECTION_NAME),
            |input: &ListTablesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_tables_step(config)?,
            complete,
        })
    }
}

impl Flow for ListTablesFlow {
    type StartInput = ListTablesInput;

    fn flow_type(&self) -> &'static str {
        "RustCodaListTables"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTablesFlow::new(client.list_tables())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listTables")?;
    let client = fixture.client()?;
    let result: TablesPage = support::read_once(
        || ListTablesFlow::new(client.list_tables()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
