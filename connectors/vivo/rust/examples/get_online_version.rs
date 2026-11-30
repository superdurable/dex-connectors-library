// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_vivo::{
    Client, GetOnlineVersionInput, GetOnlineVersionOperation, GetOnlineVersionOutput,
    new_get_online_version_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "vivo";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct PackageRequest {
    package_name: String,
}

// dex:group group-id:vivo group-label:"Vivo"
// dex:explanation text:"Complete the Flow with the selected Vivo result."
struct CompleteGetOnlineVersion;

impl Step for CompleteGetOnlineVersion {
    type Input = QueryResult<Option<GetOnlineVersionOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:vivo group-label:"Vivo"
// dex:explanation text:"Map the caller's selection to the Vivo query."
struct PrepareGetOnlineVersion {
    query: Arc<QueryStep<GetOnlineVersionInput, GetOnlineVersionOperation>>,
}
impl Step for PrepareGetOnlineVersion {
    type Input = PackageRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetOnlineVersionInput {
            package_name: request.package_name,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetOnlineVersionInput, GetOnlineVersionOperation>,
        >(&self.query, filters))
    }
}

struct GetOnlineVersionFlow {
    start: PrepareGetOnlineVersion,
    query: Arc<QueryStep<GetOnlineVersionInput, GetOnlineVersionOperation>>,
    complete: CompleteGetOnlineVersion,
}

impl GetOnlineVersionFlow {
    fn new(operation: GetOnlineVersionOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetOnlineVersion;
        let config = QueryStepConfig::new(
            "GetOnlineVersion",
            StepAnnotations::new(
                "vivo",
                "GetOnlineVersion",
                "Read the published app version.",
            ),
            operation,
            ConnectionRef::new("vivo", CONNECTION_NAME),
            |input: &GetOnlineVersionInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_online_version_step(config)?);
        Ok(Self {
            start: PrepareGetOnlineVersion {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetOnlineVersionFlow {
    type StartInput = PackageRequest;

    fn flow_type(&self) -> &'static str {
        "RustVivoGetOnlineVersion"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetOnlineVersionInput, GetOnlineVersionOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetOnlineVersionFlow::new(client.get_online_version())?)
}

#[test]
fn retries_and_returns_get_online_version() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetOnlineVersionOutput = support::read_once(
        || GetOnlineVersionFlow::new(client.get_online_version()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
