// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    AlbumSummaryPage, Client, SearchAlbumsInput, SearchAlbumsOperation, new_search_albums_step,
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
// dex:explanation text:"Return the Spotify searchAlbums result."
struct ReturnAlbumSummaryPage;

impl Step for ReturnAlbumSummaryPage {
    type Input = QueryResult<Option<AlbumSummaryPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchAlbumsFlow {
    query: QueryStep<SearchAlbumsInput, SearchAlbumsOperation>,
    complete: ReturnAlbumSummaryPage,
}

impl SearchAlbumsFlow {
    fn new(operation: SearchAlbumsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAlbumSummaryPage;
        let config = QueryStepConfig::new(
            "SearchAlbums",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify searchAlbums."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &SearchAlbumsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_albums_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchAlbumsFlow {
    type StartInput = SearchAlbumsInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifySearchAlbums"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchAlbumsFlow::new(client.search_albums())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("searchAlbums")?;
    let client = fixture.client()?;
    let result: AlbumSummaryPage = support::read_once(
        || SearchAlbumsFlow::new(client.search_albums()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
