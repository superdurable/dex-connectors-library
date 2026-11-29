// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_contentful::{
    Client, ContentfulReadOutput, GetAssetInput, GetAssetOperation, new_get_asset_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "contentful";

// dex:group group-id:contentful group-label:"Contentful"
// dex:explanation text:"Return the getAsset result."
struct ReturnContentfulReadOutput;

impl Step for ReturnContentfulReadOutput {
    type Input = QueryResult<Option<ContentfulReadOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetAssetFlow {
    query: QueryStep<GetAssetInput, GetAssetOperation>,
    complete: ReturnContentfulReadOutput,
}

impl GetAssetFlow {
    fn new(operation: GetAssetOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContentfulReadOutput;
        let config = QueryStepConfig::new(
            "GetAsset",
            StepAnnotations::new("contentful", "Contentful", "Read a published asset."),
            operation,
            ConnectionRef::new("contentful", CONNECTION_NAME),
            |input: &GetAssetInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_asset_step(config)?,
            complete,
        })
    }
}

impl Flow for GetAssetFlow {
    type StartInput = GetAssetInput;

    fn flow_type(&self) -> &'static str {
        "RustContentfulGetAsset"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAssetFlow::new(client.get_asset())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getAsset")?;
    let client = fixture.client()?;
    let result: ContentfulReadOutput = support::read_once(
        || GetAssetFlow::new(client.get_asset()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
