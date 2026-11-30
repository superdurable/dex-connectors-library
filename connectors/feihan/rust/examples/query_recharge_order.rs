// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_feihan::{
    Client, QueryRechargeOrderInput, QueryRechargeOrderOperation, RechargeOrderResult,
    new_query_recharge_order_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "feihan";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct QueryRechargeOrderRequest {
    #[serde(rename = "merchantOrderId")]
    merchant_order_id: String,
}

// dex:group group-id:order-status group-label:"QueryRechargeOrder"
// dex:explanation text:"Complete the Flow with the selected Feihan result."
struct CompleteQueryRechargeOrder;

impl Step for CompleteQueryRechargeOrder {
    type Input = QueryResult<Option<RechargeOrderResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:feihan group-label:"Feihan"
// dex:explanation text:"Map the caller's selection to the Feihan query."
struct PrepareQueryRechargeOrder {
    query: Arc<QueryStep<QueryRechargeOrderInput, QueryRechargeOrderOperation>>,
}
impl Step for PrepareQueryRechargeOrder {
    type Input = QueryRechargeOrderRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = QueryRechargeOrderInput {
            merchant_order_id: request.merchant_order_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<QueryRechargeOrderInput, QueryRechargeOrderOperation>,
        >(&self.query, filters))
    }
}

struct QueryRechargeOrderFlow {
    start: PrepareQueryRechargeOrder,
    query: Arc<QueryStep<QueryRechargeOrderInput, QueryRechargeOrderOperation>>,
    complete: CompleteQueryRechargeOrder,
}

impl QueryRechargeOrderFlow {
    fn new(operation: QueryRechargeOrderOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryRechargeOrder;
        let config = QueryStepConfig::new(
            "QueryRechargeOrder",
            StepAnnotations::new(
                "order-status",
                "QueryRechargeOrder",
                "Read the current status of a Feihan recharge order.",
            ),
            operation,
            ConnectionRef::new("feihan", CONNECTION_NAME),
            |input: &QueryRechargeOrderInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_recharge_order_step(config)?);
        Ok(Self {
            start: PrepareQueryRechargeOrder {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryRechargeOrderFlow {
    type StartInput = QueryRechargeOrderRequest;

    fn flow_type(&self) -> &'static str {
        "RustFeihanQueryRechargeOrder"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryRechargeOrderInput, QueryRechargeOrderOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryRechargeOrderFlow::new(client.query_recharge_order())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("queryRechargeOrder")?;
    let client = fixture.client()?;
    let result: RechargeOrderResult = support::read_once(
        || QueryRechargeOrderFlow::new(client.query_recharge_order()),
        QueryRechargeOrderRequest {
            merchant_order_id: "ORDER123".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
