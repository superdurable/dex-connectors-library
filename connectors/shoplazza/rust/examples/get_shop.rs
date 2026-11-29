// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_shoplazza::{
    Client, GetShopInput, GetShopOperation, GetShopOutput, new_get_shop_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "shoplazza";

// dex:group group-id:shoplazza group-label:"Shoplazza"
// dex:explanation text:"Return the getShop result."
struct ReturnGetShopOutput;

impl Step for ReturnGetShopOutput {
    type Input = QueryResult<Option<GetShopOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetShopFlow {
    query: QueryStep<GetShopInput, GetShopOperation>,
    complete: ReturnGetShopOutput,
}

impl GetShopFlow {
    fn new(operation: GetShopOperation) -> Result<Self, ValidationError> {
        let complete = ReturnGetShopOutput;
        let config = QueryStepConfig::new(
            "GetShop",
            StepAnnotations::new(
                "shoplazza",
                "Shoplazza",
                "Read the connected store’s identity and billing currency.",
            ),
            operation,
            ConnectionRef::new("shoplazza", CONNECTION_NAME),
            |input: &GetShopInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_shop_step(config)?,
            complete,
        })
    }
}

impl Flow for GetShopFlow {
    type StartInput = GetShopInput;

    fn flow_type(&self) -> &'static str {
        "RustShoplazzaGetShop"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetShopFlow::new(client.get_shop())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getShop")?;
    let client = fixture.client()?;
    let result: GetShopOutput = support::read_once(
        || GetShopFlow::new(client.get_shop()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
