// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_instagram_business::{
    Client, GetMediaInput, GetMediaOperation, InstagramMedia, new_get_media_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "instagram-business";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetMediaRequest {
    media_id: String,
}

// dex:group group-id:get-media group-label:"GetMedia"
// dex:explanation text:"Complete the Flow with the selected InstagramBusiness result."
struct CompleteGetMedia;

impl Step for CompleteGetMedia {
    type Input = QueryResult<Option<InstagramMedia>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:instagram-business group-label:"InstagramBusiness"
// dex:explanation text:"Map the caller's selection to the InstagramBusiness query."
struct PrepareGetMedia {
    query: Arc<QueryStep<GetMediaInput, GetMediaOperation>>,
}
impl Step for PrepareGetMedia {
    type Input = GetMediaRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetMediaInput {
            media_id: request.media_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetMediaInput, GetMediaOperation>,
        >(&self.query, filters))
    }
}

struct GetMediaFlow {
    start: PrepareGetMedia,
    query: Arc<QueryStep<GetMediaInput, GetMediaOperation>>,
    complete: CompleteGetMedia,
}

impl GetMediaFlow {
    fn new(operation: GetMediaOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetMedia;
        let config = QueryStepConfig::new(
            "GetMedia",
            StepAnnotations::new(
                "get-media",
                "GetMedia",
                "Read public metadata for one media object.",
            ),
            operation,
            ConnectionRef::new("instagram-business", CONNECTION_NAME),
            |input: &GetMediaInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_media_step(config)?);
        Ok(Self {
            start: PrepareGetMedia {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetMediaFlow {
    type StartInput = GetMediaRequest;

    fn flow_type(&self) -> &'static str {
        "RustInstagramBusinessGetMedia"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetMediaInput, GetMediaOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetMediaFlow::new(client.get_media())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getMedia")?;
    let client = fixture.client()?;
    let result: InstagramMedia = support::read_once(
        || GetMediaFlow::new(client.get_media()),
        GetMediaRequest {
            media_id: "17900000000000001".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
