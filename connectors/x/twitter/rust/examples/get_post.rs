// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_x_twitter::{
    Client, GetPostInput, GetPostOperation, PostMetadata, new_get_post_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "x-twitter";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetPostRequest {
    post_id: String,
}

// dex:group group-id:get-post group-label:"GetPost"
// dex:explanation text:"Complete the Flow with the selected X result."
struct CompleteGetPost;

impl Step for CompleteGetPost {
    type Input = QueryResult<Option<PostMetadata>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:x-twitter group-label:"X"
// dex:explanation text:"Map the caller's selection to the X query."
struct PrepareGetPost {
    query: Arc<QueryStep<GetPostInput, GetPostOperation>>,
}
impl Step for PrepareGetPost {
    type Input = GetPostRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetPostInput {
            post_id: request.post_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetPostInput, GetPostOperation>,
        >(&self.query, filters))
    }
}

struct GetPostFlow {
    start: PrepareGetPost,
    query: Arc<QueryStep<GetPostInput, GetPostOperation>>,
    complete: CompleteGetPost,
}

impl GetPostFlow {
    fn new(operation: GetPostOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetPost;
        let config = QueryStepConfig::new(
            "GetPost",
            StepAnnotations::new("get-post", "GetPost", "Read a public X Post by ID."),
            operation,
            ConnectionRef::new("x-twitter", CONNECTION_NAME),
            |input: &GetPostInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_post_step(config)?);
        Ok(Self {
            start: PrepareGetPost {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetPostFlow {
    type StartInput = GetPostRequest;

    fn flow_type(&self) -> &'static str {
        "RustXGetPost"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetPostInput, GetPostOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPostFlow::new(client.get_post())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getPost")?;
    let client = fixture.client()?;
    let result: PostMetadata = support::read_once(
        || GetPostFlow::new(client.get_post()),
        GetPostRequest {
            post_id: "1845123456789012345".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
