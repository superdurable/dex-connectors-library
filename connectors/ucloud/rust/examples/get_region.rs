// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_ucloud::{
    Client, GetRegionInput, GetRegionOperation, GetRegionOutput, new_get_region_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "ucloud";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct RegionRequest {}

// dex:group group-id:ucloud group-label:"UCloud"
// dex:explanation text:"Complete the Flow with the selected UCloud result."
struct CompleteGetRegion;

impl Step for CompleteGetRegion {
    type Input = QueryResult<Option<GetRegionOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:ucloud group-label:"UCloud"
// dex:explanation text:"Map the caller's selection to the UCloud query."
struct PrepareGetRegion {
    query: Arc<QueryStep<GetRegionInput, GetRegionOperation>>,
}
impl Step for PrepareGetRegion {
    type Input = RegionRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetRegionInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetRegionInput, GetRegionOperation>,
        >(&self.query, filters))
    }
}

struct GetRegionFlow {
    start: PrepareGetRegion,
    query: Arc<QueryStep<GetRegionInput, GetRegionOperation>>,
    complete: CompleteGetRegion,
}

impl GetRegionFlow {
    fn new(operation: GetRegionOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetRegion;
        let config = QueryStepConfig::new(
            "GetRegion",
            StepAnnotations::new("ucloud", "GetRegion", "Read the region list."),
            operation,
            ConnectionRef::new("ucloud", CONNECTION_NAME),
            |input: &GetRegionInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_region_step(config)?);
        Ok(Self {
            start: PrepareGetRegion {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetRegionFlow {
    type StartInput = RegionRequest;

    fn flow_type(&self) -> &'static str {
        "RustUCloudGetRegion"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetRegionInput, GetRegionOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetRegionFlow::new(client.get_region())?)
}

#[test]
fn retries_and_returns_get_region() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetRegionOutput = support::read_once(
        || GetRegionFlow::new(client.get_region()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
