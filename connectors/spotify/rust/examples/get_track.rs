// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    Client, GetTrackInput, GetTrackOperation, TrackSummary, new_get_track_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "spotify-playlist-reader";

// dex:group group-id:spotify group-label:"Spotify"
// dex:explanation text:"Return the Spotify getTrack result."
struct ReturnTrackSummary;

impl Step for ReturnTrackSummary {
    type Input = QueryResult<Option<TrackSummary>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTrackFlow {
    query: QueryStep<GetTrackInput, GetTrackOperation>,
    complete: ReturnTrackSummary,
}

impl GetTrackFlow {
    fn new(operation: GetTrackOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTrackSummary;
        let config = QueryStepConfig::new(
            "GetTrack",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify getTrack."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &GetTrackInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_track_step(config)?,
            complete,
        })
    }
}

impl Flow for GetTrackFlow {
    type StartInput = GetTrackInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyGetTrack"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTrackFlow::new(client.get_track())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("getTrack")?;
    let client = fixture.client()?;
    let result: TrackSummary = support::read_once(
        || GetTrackFlow::new(client.get_track()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
