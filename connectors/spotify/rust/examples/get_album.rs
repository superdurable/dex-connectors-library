// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_spotify::{
    AlbumSummary, Client, GetAlbumInput, GetAlbumOperation, new_get_album_step,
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
// dex:explanation text:"Return the Spotify getAlbum result."
struct ReturnAlbumSummary;

impl Step for ReturnAlbumSummary {
    type Input = QueryResult<Option<AlbumSummary>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetAlbumFlow {
    query: QueryStep<GetAlbumInput, GetAlbumOperation>,
    complete: ReturnAlbumSummary,
}

impl GetAlbumFlow {
    fn new(operation: GetAlbumOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAlbumSummary;
        let config = QueryStepConfig::new(
            "GetAlbum",
            StepAnnotations::new("spotify", "Spotify", "Read Spotify getAlbum."),
            operation,
            ConnectionRef::new("spotify", CONNECTION_NAME),
            |input: &GetAlbumInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_album_step(config)?,
            complete,
        })
    }
}

impl Flow for GetAlbumFlow {
    type StartInput = GetAlbumInput;

    fn flow_type(&self) -> &'static str {
        "RustSpotifyGetAlbum"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAlbumFlow::new(client.get_album())?)
}
#[test]
fn reads_recorded_result_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::SpotifyFixture::new("getAlbum")?;
    let client = fixture.client()?;
    let result: AlbumSummary = support::read_once(
        || GetAlbumFlow::new(client.get_album()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    fixture.verify()?;
    Ok(())
}
