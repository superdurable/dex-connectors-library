// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_youzan::{
    Client, GetShopBasicInput, GetShopBasicOperation, ShopBasic, new_get_shop_basic_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "youzan";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ShopBasicRequest {}

// dex:group group-id:get-shop-basic group-label:"GetShopBasic"
// dex:explanation text:"Complete the Flow with the selected Youzan result."
struct CompleteGetShopBasic;

impl Step for CompleteGetShopBasic {
    type Input = QueryResult<Option<ShopBasic>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:youzan group-label:"Youzan"
// dex:explanation text:"Map the caller's selection to the Youzan query."
struct PrepareGetShopBasic {
    query: Arc<QueryStep<GetShopBasicInput, GetShopBasicOperation>>,
}
impl Step for PrepareGetShopBasic {
    type Input = ShopBasicRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetShopBasicInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetShopBasicInput, GetShopBasicOperation>,
        >(&self.query, filters))
    }
}

struct GetShopBasicFlow {
    start: PrepareGetShopBasic,
    query: Arc<QueryStep<GetShopBasicInput, GetShopBasicOperation>>,
    complete: CompleteGetShopBasic,
}

impl GetShopBasicFlow {
    fn new(operation: GetShopBasicOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetShopBasic;
        let config = QueryStepConfig::new(
            "GetShopBasic",
            StepAnnotations::new(
                "get-shop-basic",
                "GetShopBasic",
                "Read the authorized shop identity.",
            ),
            operation,
            ConnectionRef::new("youzan", CONNECTION_NAME),
            |input: &GetShopBasicInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_shop_basic_step(config)?);
        Ok(Self {
            start: PrepareGetShopBasic {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetShopBasicFlow {
    type StartInput = ShopBasicRequest;

    fn flow_type(&self) -> &'static str {
        "RustYouzanGetShopBasic"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetShopBasicInput, GetShopBasicOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetShopBasicFlow::new(client.get_shop_basic())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new());
    let client = fixture.client()?;
    let result: ShopBasic = support::read_once(
        || GetShopBasicFlow::new(client.get_shop_basic()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
