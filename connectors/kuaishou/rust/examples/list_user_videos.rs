// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_kuaishou::{
    Client, ListUserVideosInput, ListUserVideosOperation, UserVideosPage, new_list_user_videos_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "kuaishou";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct VideoPageRequest {
    #[serde(default)]
    cursor: String,
}

// dex:group group-id:kuaishou group-label:"Kuaishou"
// dex:explanation text:"Complete the Flow with the selected Kuaishou result."
struct CompleteListUserVideos;

impl Step for CompleteListUserVideos {
    type Input = QueryResult<Option<UserVideosPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:kuaishou group-label:"Kuaishou"
// dex:explanation text:"Request metadata for the connected Kuaishou application."
struct PrepareListUserVideos {
    query: Arc<QueryStep<ListUserVideosInput, ListUserVideosOperation>>,
}
impl Step for PrepareListUserVideos {
    type Input = VideoPageRequest;
    fn execute(&self, _: &mut Context, page: Self::Input) -> HandlerResult<StepDecision> {
        let input = ListUserVideosInput {
            cursor: page.cursor,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListUserVideosInput, ListUserVideosOperation>,
        >(&self.query, input))
    }
}

struct ListUserVideosFlow {
    start: PrepareListUserVideos,
    query: Arc<QueryStep<ListUserVideosInput, ListUserVideosOperation>>,
    complete: CompleteListUserVideos,
}

impl ListUserVideosFlow {
    fn new(operation: ListUserVideosOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListUserVideos;
        let config = QueryStepConfig::new(
            "ListUserVideos",
            StepAnnotations::new(
                "kuaishou",
                "ListUserVideos",
                "Read the authorized video metadata.",
            ),
            operation,
            ConnectionRef::new("kuaishou", CONNECTION_NAME),
            |input: &ListUserVideosInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_user_videos_step(config)?);
        Ok(Self {
            start: PrepareListUserVideos {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListUserVideosFlow {
    type StartInput = VideoPageRequest;

    fn flow_type(&self) -> &'static str {
        "RustKuaishouListUserVideos"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListUserVideosInput, ListUserVideosOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListUserVideosFlow::new(client.list_user_videos())?)
}

#[test]
fn retries_and_returns_list_user_videos() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listUserVideos-signed-maximum")?;
    let client = provider.client()?;
    let result: UserVideosPage = support::read_once(
        || ListUserVideosFlow::new(client.list_user_videos()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
