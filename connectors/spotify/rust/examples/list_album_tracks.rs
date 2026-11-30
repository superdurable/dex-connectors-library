// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    AlbumTrackPage, Client, ListAlbumTracksInput, ListAlbumTracksOperation,
    new_list_album_tracks_step,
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
// dex:explanation text:"Return the Spotify listAlbumTracks result."
struct ReturnAlbumTrackPage;

impl Step for ReturnAlbumTrackPage {
    type Input = QueryResult<Option<AlbumTrackPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListAlbumTracksFlow {
    query: QueryStep<ListAlbumTracksInput, ListAlbumTracksOperation>,
    complete: ReturnAlbumTrackPage,
}

impl ListAlbumTracksFlow {
    fn new(operation: ListAlbumTracksOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAlbumTrackPage;
        let config = QueryStepConfig::new(
            "ListAlbumTracks",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify listAlbumTracks."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &ListAlbumTracksInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_album_tracks_step(config)?,
            complete,
        })
    }
}

impl Flow for ListAlbumTracksFlow {
    type StartInput = ListAlbumTracksInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyListAlbumTracks"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListAlbumTracksFlow::new(client.list_album_tracks())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("listAlbumTracks")?;
    let client = fixture.client()?;
    let result: AlbumTrackPage = support::read_once(
        || ListAlbumTracksFlow::new(client.list_album_tracks()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
