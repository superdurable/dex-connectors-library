// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    Client, ListUserPlaylistsInput, ListUserPlaylistsOperation, PlaylistSummaryPage,
    new_list_user_playlists_step,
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
// dex:explanation text:"Return the Spotify listUserPlaylists result."
struct ReturnPlaylistSummaryPage;

impl Step for ReturnPlaylistSummaryPage {
    type Input = QueryResult<Option<PlaylistSummaryPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListUserPlaylistsFlow {
    query: QueryStep<ListUserPlaylistsInput, ListUserPlaylistsOperation>,
    complete: ReturnPlaylistSummaryPage,
}

impl ListUserPlaylistsFlow {
    fn new(operation: ListUserPlaylistsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPlaylistSummaryPage;
        let config = QueryStepConfig::new(
            "ListUserPlaylists",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify listUserPlaylists."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &ListUserPlaylistsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_user_playlists_step(config)?,
            complete,
        })
    }
}

impl Flow for ListUserPlaylistsFlow {
    type StartInput = ListUserPlaylistsInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyListUserPlaylists"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListUserPlaylistsFlow::new(client.list_user_playlists())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("listUserPlaylists")?;
    let client = fixture.client()?;
    let result: PlaylistSummaryPage = support::read_once(
        || ListUserPlaylistsFlow::new(client.list_user_playlists()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
