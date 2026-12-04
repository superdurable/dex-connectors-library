// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_honor::{
    Client, LookupAppIDInput, LookupAppIDOperation, LookupAppIDOutput, new_lookup_app_id_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "honor";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct PackageRequest {
    package_name: String,
}

// dex:group group-id:honor group-label:"Honor"
// dex:explanation text:"Complete the Flow with the selected Honor result."
struct CompleteLookupAppID;

impl Step for CompleteLookupAppID {
    type Input = QueryResult<Option<LookupAppIDOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:honor group-label:"Honor"
// dex:explanation text:"Map the caller's selection to the Honor query."
struct PrepareLookupAppID {
    query: Arc<QueryStep<LookupAppIDInput, LookupAppIDOperation>>,
}
impl Step for PrepareLookupAppID {
    type Input = PackageRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = LookupAppIDInput {
            package_name: request.package_name,
        };
        Ok(StepDecision::go_to::<
            QueryStep<LookupAppIDInput, LookupAppIDOperation>,
        >(&self.query, filters))
    }
}

struct LookupAppIDFlow {
    start: PrepareLookupAppID,
    query: Arc<QueryStep<LookupAppIDInput, LookupAppIDOperation>>,
    complete: CompleteLookupAppID,
}

impl LookupAppIDFlow {
    fn new(operation: LookupAppIDOperation) -> Result<Self, ValidationError> {
        let complete = CompleteLookupAppID;
        let config = QueryStepConfig::new(
            "LookupAppID",
            StepAnnotations::new("honor", "LookupAppID", "Read the owned app ID."),
            operation,
            ConnectionRef::new("honor", CONNECTION_NAME),
            |input: &LookupAppIDInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_lookup_app_id_step(config)?);
        Ok(Self {
            start: PrepareLookupAppID {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for LookupAppIDFlow {
    type StartInput = PackageRequest;

    fn flow_type(&self) -> &'static str {
        "RustHonorLookupAppID"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<LookupAppIDInput, LookupAppIDOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(LookupAppIDFlow::new(client.lookup_app_id())?)
}

#[test]
fn retries_and_returns_lookup_app_id() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: LookupAppIDOutput = support::read_once(
        || LookupAppIDFlow::new(client.lookup_app_id()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 4);
    Ok(())
}
