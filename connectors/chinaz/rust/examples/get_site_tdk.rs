// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chinaz::{
    Client, GetSiteTDKInput, GetSiteTDKOperation, SiteTDK, new_get_site_tdk_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "chinaz";

// dex:group group-id:chinaz group-label:"Chinaz"
// dex:explanation text:"Return the getSiteTDK result."
struct ReturnSiteTDK;

impl Step for ReturnSiteTDK {
    type Input = QueryResult<Option<SiteTDK>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSiteTDKFlow {
    query: QueryStep<GetSiteTDKInput, GetSiteTDKOperation>,
    complete: ReturnSiteTDK,
}

impl GetSiteTDKFlow {
    fn new(operation: GetSiteTDKOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSiteTDK;
        let config = QueryStepConfig::new(
            "GetSiteTDK",
            StepAnnotations::new(
                "chinaz",
                "Chinaz",
                "Read the indexed metadata for one public domain.",
            ),
            operation,
            ConnectionRef::new("chinaz", CONNECTION_NAME),
            |input: &GetSiteTDKInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_site_tdk_step(config)?,
            complete,
        })
    }
}

impl Flow for GetSiteTDKFlow {
    type StartInput = GetSiteTDKInput;

    fn flow_type(&self) -> &'static str {
        "RustChinazGetSiteTDK"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSiteTDKFlow::new(client.get_site_tdk())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getSiteTDK")?;
    let client = fixture.client()?;
    let result: SiteTDK = support::read_once(
        || GetSiteTDKFlow::new(client.get_site_tdk()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
