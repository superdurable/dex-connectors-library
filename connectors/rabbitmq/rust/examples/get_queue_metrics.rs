// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_rabbitmq::{
    Client, GetQueueMetricsInput, GetQueueMetricsOperation, QueueMetrics,
    new_get_queue_metrics_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "rabbitmq";

// dex:group group-id:rabbitmq group-label:"RabbitMQ"
// dex:explanation text:"Return the RabbitMQ operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = QueryResult<Option<QueueMetrics>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetQueueMetricsFlow {
    query: QueryStep<GetQueueMetricsInput, GetQueueMetricsOperation>,
    complete: ReturnRecord,
}

impl GetQueueMetricsFlow {
    fn new(operation: GetQueueMetricsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = QueryStepConfig::new(
            "GetQueueMetrics",
            StepAnnotations::new(
                "rabbitmq",
                "RabbitMQ",
                "Read the queue counters in the selected virtual host.",
            ),
            operation,
            ConnectionRef::new("rabbitmq", CONNECTION_NAME),
            |input: &GetQueueMetricsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_queue_metrics_step(config)?,
            complete,
        })
    }
}

impl Flow for GetQueueMetricsFlow {
    type StartInput = GetQueueMetricsInput;

    fn flow_type(&self) -> &'static str {
        "RustRabbitMQGetQueueMetrics"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetQueueMetricsFlow::new(client.get_queue_metrics())?)
}

#[test]
fn retries_and_returns_get_queue_metrics() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RabbitMQApi::start("getQueueMetrics-found")?;
    let client = provider.client()?;
    let result: QueueMetrics = support::read_once(
        || GetQueueMetricsFlow::new(client.get_queue_metrics()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
