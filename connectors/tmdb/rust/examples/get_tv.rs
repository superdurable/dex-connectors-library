// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tmdb::{Client, GetTVInput, GetTVOperation, TVSeries, new_get_tv_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tmdb";

/// Start form for the TMDB getTV Flow.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct GetTVRequest {
    id: i64,
}

// dex:group group-id:get-tv group-label:"GetTV"
// dex:explanation text:"Complete the Flow with the selected TMDB result."
struct CompleteGetTV;

impl Step for CompleteGetTV {
    type Input = QueryResult<Option<TVSeries>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tmdb group-label:"TMDB"
// dex:explanation text:"Map the caller's selection to the TMDB query."
struct PrepareGetTV {
    query: Arc<QueryStep<GetTVInput, GetTVOperation>>,
}
impl Step for PrepareGetTV {
    type Input = GetTVRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(
            StepDecision::go_to::<QueryStep<GetTVInput, GetTVOperation>>(
                &self.query,
                GetTVInput { id: request.id },
            ),
        )
    }
}

struct GetTVFlow {
    start: PrepareGetTV,
    query: Arc<QueryStep<GetTVInput, GetTVOperation>>,
    complete: CompleteGetTV,
}

impl GetTVFlow {
    fn new(operation: GetTVOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetTV;
        let config = QueryStepConfig::new(
            "GetTV",
            StepAnnotations::new("get-tv", "GetTV", "Read one TMDB series by ID."),
            operation,
            ConnectionRef::new("tmdb", CONNECTION_NAME),
            |input: &GetTVInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_tv_step(config)?);
        Ok(Self {
            start: PrepareGetTV {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetTVFlow {
    type StartInput = GetTVRequest;

    fn flow_type(&self) -> &'static str {
        "RustTMDBGetTV"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetTVInput, GetTVOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTVFlow::new(client.get_tv())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getTV")?;
    let client = fixture.client()?;
    let result: TVSeries = support::read_once(
        || GetTVFlow::new(client.get_tv()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
