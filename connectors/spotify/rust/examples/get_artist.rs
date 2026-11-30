// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    ArtistSummary, Client, GetArtistInput, GetArtistOperation, new_get_artist_step,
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
// dex:explanation text:"Return the Spotify getArtist result."
struct ReturnArtistSummary;

impl Step for ReturnArtistSummary {
    type Input = QueryResult<Option<ArtistSummary>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetArtistFlow {
    query: QueryStep<GetArtistInput, GetArtistOperation>,
    complete: ReturnArtistSummary,
}

impl GetArtistFlow {
    fn new(operation: GetArtistOperation) -> Result<Self, ValidationError> {
        let complete = ReturnArtistSummary;
        let config = QueryStepConfig::new(
            "GetArtist",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify getArtist."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &GetArtistInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_artist_step(config)?,
            complete,
        })
    }
}

impl Flow for GetArtistFlow {
    type StartInput = GetArtistInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyGetArtist"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetArtistFlow::new(client.get_artist())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("getArtist")?;
    let client = fixture.client()?;
    let result: ArtistSummary = support::read_once(
        || GetArtistFlow::new(client.get_artist()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
