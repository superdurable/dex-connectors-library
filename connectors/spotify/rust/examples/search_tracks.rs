// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    Client, SearchTracksInput, SearchTracksOperation, TrackSummaryPage, new_search_tracks_step,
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
// dex:explanation text:"Return the Spotify searchTracks result."
struct ReturnTrackSummaryPage;

impl Step for ReturnTrackSummaryPage {
    type Input = QueryResult<Option<TrackSummaryPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchTracksFlow {
    query: QueryStep<SearchTracksInput, SearchTracksOperation>,
    complete: ReturnTrackSummaryPage,
}

impl SearchTracksFlow {
    fn new(operation: SearchTracksOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTrackSummaryPage;
        let config = QueryStepConfig::new(
            "SearchTracks",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify searchTracks."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &SearchTracksInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_tracks_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchTracksFlow {
    type StartInput = SearchTracksInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifySearchTracks"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchTracksFlow::new(client.search_tracks())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("searchTracks")?;
    let client = fixture.client()?;
    let result: TrackSummaryPage = support::read_once(
        || SearchTracksFlow::new(client.search_tracks()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
