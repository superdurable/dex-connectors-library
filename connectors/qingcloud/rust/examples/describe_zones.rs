// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_qingcloud::{
    Client, DescribeZonesInput, DescribeZonesOperation, ZonesPage, new_describe_zones_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "qingcloud";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ZoneRequest {}

// dex:group group-id:qingcloud group-label:"QingCloud"
// dex:explanation text:"Complete the Flow with the selected QingCloud result."
struct CompleteDescribeZones;

impl Step for CompleteDescribeZones {
    type Input = QueryResult<Option<ZonesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:qingcloud group-label:"QingCloud"
// dex:explanation text:"Map the caller's selection to the QingCloud query."
struct PrepareDescribeZones {
    query: Arc<QueryStep<DescribeZonesInput, DescribeZonesOperation>>,
}
impl Step for PrepareDescribeZones {
    type Input = ZoneRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = DescribeZonesInput {};
        Ok(StepDecision::go_to::<
            QueryStep<DescribeZonesInput, DescribeZonesOperation>,
        >(&self.query, filters))
    }
}

struct DescribeZonesFlow {
    start: PrepareDescribeZones,
    query: Arc<QueryStep<DescribeZonesInput, DescribeZonesOperation>>,
    complete: CompleteDescribeZones,
}

impl DescribeZonesFlow {
    fn new(operation: DescribeZonesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDescribeZones;
        let config = QueryStepConfig::new(
            "DescribeZones",
            StepAnnotations::new("qingcloud", "DescribeZones", "Read the zone list."),
            operation,
            ConnectionRef::new("qingcloud", CONNECTION_NAME),
            |input: &DescribeZonesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_describe_zones_step(config)?);
        Ok(Self {
            start: PrepareDescribeZones {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for DescribeZonesFlow {
    type StartInput = ZoneRequest;

    fn flow_type(&self) -> &'static str {
        "RustQingCloudDescribeZones"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<DescribeZonesInput, DescribeZonesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DescribeZonesFlow::new(client.describe_zones())?)
}

#[test]
fn retries_and_returns_describe_zones() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new()?;
    let client = provider.client()?;
    let result: ZonesPage = support::read_once(
        || DescribeZonesFlow::new(client.describe_zones()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
