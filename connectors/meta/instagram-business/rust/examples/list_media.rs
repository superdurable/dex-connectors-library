// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_instagram_business::{
    Client, ListMediaInput, ListMediaOperation, MediaListPage, new_list_media_step,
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
struct ListMediaRequest {
    ig_user_id: String,
    #[serde(default)]
    after: String,
}

// dex:group group-id:list-media group-label:"ListMedia"
// dex:explanation text:"Complete the Flow with the selected InstagramBusiness result."
struct CompleteListMedia;

impl Step for CompleteListMedia {
    type Input = QueryResult<Option<MediaListPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:instagram-business group-label:"InstagramBusiness"
// dex:explanation text:"Map the caller's selection to the InstagramBusiness query."
struct PrepareListMedia {
    query: Arc<QueryStep<ListMediaInput, ListMediaOperation>>,
}
impl Step for PrepareListMedia {
    type Input = ListMediaRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListMediaInput {
            ig_user_id: request.ig_user_id,
            after: request.after,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListMediaInput, ListMediaOperation>,
        >(&self.query, filters))
    }
}

struct ListMediaFlow {
    start: PrepareListMedia,
    query: Arc<QueryStep<ListMediaInput, ListMediaOperation>>,
    complete: CompleteListMedia,
}

impl ListMediaFlow {
    fn new(operation: ListMediaOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListMedia;
        let config = QueryStepConfig::new(
            "ListMedia",
            StepAnnotations::new(
                "list-media",
                "ListMedia",
                "List one page of media for a professional account.",
            ),
            operation,
            ConnectionRef::new("instagram-business", CONNECTION_NAME),
            |input: &ListMediaInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_media_step(config)?);
        Ok(Self {
            start: PrepareListMedia {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListMediaFlow {
    type StartInput = ListMediaRequest;

    fn flow_type(&self) -> &'static str {
        "RustInstagramBusinessListMedia"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListMediaInput, ListMediaOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListMediaFlow::new(client.list_media())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listMedia")?;
    let client = fixture.client()?;
    let result: MediaListPage = support::read_once(
        || ListMediaFlow::new(client.list_media()),
        ListMediaRequest {
            ig_user_id: "17900000000000001".into(),
            after: "cursor/+value".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
