// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_lianlianpay::{
    Client, PaymentStatusResult, QueryPaymentStatusInput, QueryPaymentStatusOperation,
    new_query_payment_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "lianlianpay";

/// The connection identifies the merchant account.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct QueryPaymentStatusRequest {
    merchant_order_id: String,
}

// dex:group group-id:payment group-label:"QueryPaymentStatus"
// dex:explanation text:"Complete the Flow with the selected LianLianPay result."
struct CompleteQueryPaymentStatus;

impl Step for CompleteQueryPaymentStatus {
    type Input = QueryResult<Option<PaymentStatusResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:lianlianpay group-label:"LianLianPay"
// dex:explanation text:"Read the payment status for the merchant account."
struct PrepareQueryPaymentStatus {
    query: Arc<QueryStep<QueryPaymentStatusInput, QueryPaymentStatusOperation>>,
}
impl Step for PrepareQueryPaymentStatus {
    type Input = QueryPaymentStatusRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let request = QueryPaymentStatusInput {
            merchant_order_id: input.merchant_order_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<QueryPaymentStatusInput, QueryPaymentStatusOperation>,
        >(&self.query, request))
    }
}

struct QueryPaymentStatusFlow {
    start: PrepareQueryPaymentStatus,
    query: Arc<QueryStep<QueryPaymentStatusInput, QueryPaymentStatusOperation>>,
    complete: CompleteQueryPaymentStatus,
}

impl QueryPaymentStatusFlow {
    fn new(operation: QueryPaymentStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryPaymentStatus;
        let config = QueryStepConfig::new(
            "QueryPaymentStatus",
            StepAnnotations::new(
                "payment",
                "QueryPaymentStatus",
                "Read the authorized merchant payment status.",
            ),
            operation,
            ConnectionRef::new("lianlianpay", CONNECTION_NAME),
            |input: &QueryPaymentStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_payment_status_step(config)?);
        Ok(Self {
            start: PrepareQueryPaymentStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryPaymentStatusFlow {
    type StartInput = QueryPaymentStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustLianLianPayQueryPaymentStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryPaymentStatusInput, QueryPaymentStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryPaymentStatusFlow::new(client.query_payment_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "queryPaymentStatus-found",
    ));
    let client = fixture.client()?;
    let result: PaymentStatusResult = support::read_once(
        || QueryPaymentStatusFlow::new(client.query_payment_status()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
