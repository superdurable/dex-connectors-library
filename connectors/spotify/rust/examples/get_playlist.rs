// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    Client, GetPlaylistInput, GetPlaylistOperation, PlaylistSummary, new_get_playlist_step,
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
// dex:explanation text:"Return the Spotify getPlaylist result."
struct ReturnPlaylistSummary;

impl Step for ReturnPlaylistSummary {
    type Input = QueryResult<Option<PlaylistSummary>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetPlaylistFlow {
    query: QueryStep<GetPlaylistInput, GetPlaylistOperation>,
    complete: ReturnPlaylistSummary,
}

impl GetPlaylistFlow {
    fn new(operation: GetPlaylistOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPlaylistSummary;
        let config = QueryStepConfig::new(
            "GetPlaylist",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify getPlaylist."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &GetPlaylistInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_playlist_step(config)?,
            complete,
        })
    }
}

impl Flow for GetPlaylistFlow {
    type StartInput = GetPlaylistInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyGetPlaylist"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPlaylistFlow::new(client.get_playlist())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("getPlaylist")?;
    let client = fixture.client()?;
    let result: PlaylistSummary = support::read_once(
        || GetPlaylistFlow::new(client.get_playlist()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
