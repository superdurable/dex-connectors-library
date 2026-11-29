// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_easyapi::{
    Client, QueryShopInput, QueryShopOperation, ShopResult, new_query_shop_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "easyapi";

// dex:group group-id:shops group-label:"Shops"
// dex:explanation text:"Return the shop metadata."
struct ReturnShop;

impl Step for ReturnShop {
    type Input = QueryResult<Option<ShopResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct QueryShopFlow {
    query: QueryStep<QueryShopInput, QueryShopOperation>,
    complete: ReturnShop,
}

impl QueryShopFlow {
    fn new(operation: QueryShopOperation) -> Result<Self, ValidationError> {
        let complete = ReturnShop;
        let config = QueryStepConfig::new(
            "QueryShop",
            StepAnnotations::new("shops", "Shops", "Read the shop metadata."),
            operation,
            ConnectionRef::new("easyapi", CONNECTION_NAME),
            |input: &QueryShopInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_query_shop_step(config)?,
            complete,
        })
    }
}

impl Flow for QueryShopFlow {
    type StartInput = QueryShopInput;

    fn flow_type(&self) -> &'static str {
        "RustEasyAPIQueryShop"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryShopFlow::new(client.query_shop())?)
}

#[test]
fn retries_and_returns_only_metadata() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: ShopResult = support::read_once(
        || QueryShopFlow::new(client.query_shop()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
