// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_lixinger::{
    Client, ListStockCompaniesInput, ListStockCompaniesOperation, ListStockCompaniesOutput,
    new_list_stock_companies_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "lixinger";

// dex:group group-id:lixinger group-label:"Lixinger"
// dex:explanation text:"Return the listStockCompanies result."
struct ReturnListStockCompaniesOutput;

impl Step for ReturnListStockCompaniesOutput {
    type Input = QueryResult<Option<ListStockCompaniesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListStockCompaniesFlow {
    query: QueryStep<ListStockCompaniesInput, ListStockCompaniesOperation>,
    complete: ReturnListStockCompaniesOutput,
}

impl ListStockCompaniesFlow {
    fn new(operation: ListStockCompaniesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnListStockCompaniesOutput;
        let config = QueryStepConfig::new(
            "ListStockCompanies",
            StepAnnotations::new(
                "lixinger",
                "Lixinger",
                "Read listing metadata for the selected stock codes.",
            ),
            operation,
            ConnectionRef::new("lixinger", CONNECTION_NAME),
            |input: &ListStockCompaniesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_stock_companies_step(config)?,
            complete,
        })
    }
}

impl Flow for ListStockCompaniesFlow {
    type StartInput = ListStockCompaniesInput;

    fn flow_type(&self) -> &'static str {
        "RustLixingerListStockCompanies"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListStockCompaniesFlow::new(client.list_stock_companies())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listStockCompanies")?;
    let client = fixture.client()?;
    let result: ListStockCompaniesOutput = support::read_once(
        || ListStockCompaniesFlow::new(client.list_stock_companies()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
