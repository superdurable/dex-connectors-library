// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    Client, ListPlaylistTracksInput, ListPlaylistTracksOperation, PlaylistTrackPage,
    new_list_playlist_tracks_step,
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
// dex:explanation text:"Return the Spotify listPlaylistTracks result."
struct ReturnPlaylistTrackPage;

impl Step for ReturnPlaylistTrackPage {
    type Input = QueryResult<Option<PlaylistTrackPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListPlaylistTracksFlow {
    query: QueryStep<ListPlaylistTracksInput, ListPlaylistTracksOperation>,
    complete: ReturnPlaylistTrackPage,
}

impl ListPlaylistTracksFlow {
    fn new(operation: ListPlaylistTracksOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPlaylistTrackPage;
        let config = QueryStepConfig::new(
            "ListPlaylistTracks",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify listPlaylistTracks."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &ListPlaylistTracksInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_playlist_tracks_step(config)?,
            complete,
        })
    }
}

impl Flow for ListPlaylistTracksFlow {
    type StartInput = ListPlaylistTracksInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyListPlaylistTracks"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListPlaylistTracksFlow::new(client.list_playlist_tracks())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("listPlaylistTracks")?;
    let client = fixture.client()?;
    let result: PlaylistTrackPage = support::read_once(
        || ListPlaylistTracksFlow::new(client.list_playlist_tracks()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
