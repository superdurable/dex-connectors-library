// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    ArtistSummaryPage, Client, SearchArtistsInput, SearchArtistsOperation, new_search_artists_step,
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
// dex:explanation text:"Return the Spotify searchArtists result."
struct ReturnArtistSummaryPage;

impl Step for ReturnArtistSummaryPage {
    type Input = QueryResult<Option<ArtistSummaryPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchArtistsFlow {
    query: QueryStep<SearchArtistsInput, SearchArtistsOperation>,
    complete: ReturnArtistSummaryPage,
}

impl SearchArtistsFlow {
    fn new(operation: SearchArtistsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnArtistSummaryPage;
        let config = QueryStepConfig::new(
            "SearchArtists",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify searchArtists."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &SearchArtistsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_artists_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchArtistsFlow {
    type StartInput = SearchArtistsInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifySearchArtists"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchArtistsFlow::new(client.search_artists())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("searchArtists")?;
    let client = fixture.client()?;
    let result: ArtistSummaryPage = support::read_once(
        || SearchArtistsFlow::new(client.search_artists()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
