// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    AlbumSummaryPage, Client, ListArtistAlbumsInput, ListArtistAlbumsOperation,
    new_list_artist_albums_step,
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
// dex:explanation text:"Return the Spotify listArtistAlbums result."
struct ReturnAlbumSummaryPage;

impl Step for ReturnAlbumSummaryPage {
    type Input = QueryResult<Option<AlbumSummaryPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListArtistAlbumsFlow {
    query: QueryStep<ListArtistAlbumsInput, ListArtistAlbumsOperation>,
    complete: ReturnAlbumSummaryPage,
}

impl ListArtistAlbumsFlow {
    fn new(operation: ListArtistAlbumsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAlbumSummaryPage;
        let config = QueryStepConfig::new(
            "ListArtistAlbums",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify listArtistAlbums."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &ListArtistAlbumsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_artist_albums_step(config)?,
            complete,
        })
    }
}

impl Flow for ListArtistAlbumsFlow {
    type StartInput = ListArtistAlbumsInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyListArtistAlbums"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListArtistAlbumsFlow::new(client.list_artist_albums())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("listArtistAlbums")?;
    let client = fixture.client()?;
    let result: AlbumSummaryPage = support::read_once(
        || ListArtistAlbumsFlow::new(client.list_artist_albums()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
