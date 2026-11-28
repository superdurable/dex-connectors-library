// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meituan::{
    Client, OrderStatusResult, QueryOrderStatusInput, QueryOrderStatusOperation,
    new_query_order_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "meituan";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct QueryOrderStatusRequest {
    delivery_id: i64,
    meituan_order_id: String,
}

// dex:group group-id:order-status group-label:"QueryOrderStatus"
// dex:explanation text:"Complete the Flow with the selected Meituan result."
struct CompleteQueryOrderStatus;

impl Step for CompleteQueryOrderStatus {
    type Input = QueryResult<Option<OrderStatusResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:meituan group-label:"Meituan"
// dex:explanation text:"Map the caller's selection to the Meituan query."
struct PrepareQueryOrderStatus {
    query: Arc<QueryStep<QueryOrderStatusInput, QueryOrderStatusOperation>>,
}
impl Step for PrepareQueryOrderStatus {
    type Input = QueryOrderStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = QueryOrderStatusInput {
            delivery_id: request.delivery_id,
            meituan_order_id: request.meituan_order_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<QueryOrderStatusInput, QueryOrderStatusOperation>,
        >(&self.query, filters))
    }
}

struct QueryOrderStatusFlow {
    start: PrepareQueryOrderStatus,
    query: Arc<QueryStep<QueryOrderStatusInput, QueryOrderStatusOperation>>,
    complete: CompleteQueryOrderStatus,
}

impl QueryOrderStatusFlow {
    fn new(operation: QueryOrderStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryOrderStatus;
        let config = QueryStepConfig::new(
            "QueryOrderStatus",
            StepAnnotations::new(
                "order-status",
                "QueryOrderStatus",
                "Read the current status of a Meituan delivery order.",
            ),
            operation,
            ConnectionRef::new("meituan", CONNECTION_NAME),
            |input: &QueryOrderStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_order_status_step(config)?);
        Ok(Self {
            start: PrepareQueryOrderStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryOrderStatusFlow {
    type StartInput = QueryOrderStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustMeituanQueryOrderStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryOrderStatusInput, QueryOrderStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryOrderStatusFlow::new(client.query_order_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("queryOrderStatus")?;
    let client = fixture.client()?;
    let result: OrderStatusResult = support::read_once(
        || QueryOrderStatusFlow::new(client.query_order_status()),
        QueryOrderStatusRequest {
            delivery_id: 123456,
            meituan_order_id: "MT123456789".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
