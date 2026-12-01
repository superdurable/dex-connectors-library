// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_hootsuite::{
    Client, ListScheduledPostsInput, ListScheduledPostsOperation, ScheduledPostsPage,
    new_list_scheduled_posts_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "hootsuite";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListScheduledPostsRequest {
    start_time: String,
    end_time: String,
    #[serde(default)]
    social_profile_id: String,
    #[serde(default)]
    cursor: String,
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Complete the Flow with the selected Hootsuite result."
struct CompleteListScheduledPosts;

impl Step for CompleteListScheduledPosts {
    type Input = QueryResult<Option<ScheduledPostsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Read one page of scheduled Hootsuite posts."
struct PrepareListScheduledPosts {
    query: Arc<QueryStep<ListScheduledPostsInput, ListScheduledPostsOperation>>,
}
impl Step for PrepareListScheduledPosts {
    type Input = ListScheduledPostsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListScheduledPostsInput, ListScheduledPostsOperation>,
        >(
            &self.query,
            ListScheduledPostsInput {
                start_time: input.start_time,
                end_time: input.end_time,
                social_profile_id: input.social_profile_id,
                cursor: input.cursor,
            },
        ))
    }
}

struct ListScheduledPostsFlow {
    start: PrepareListScheduledPosts,
    query: Arc<QueryStep<ListScheduledPostsInput, ListScheduledPostsOperation>>,
    complete: CompleteListScheduledPosts,
}

impl ListScheduledPostsFlow {
    fn new(operation: ListScheduledPostsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListScheduledPosts;
        let config = QueryStepConfig::new(
            "ListScheduledPosts",
            StepAnnotations::new(
                "hootsuite",
                "ListScheduledPosts",
                "Read one page of scheduled Hootsuite posts.",
            ),
            operation,
            ConnectionRef::new("hootsuite", CONNECTION_NAME),
            |input: &ListScheduledPostsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_scheduled_posts_step(config)?);
        Ok(Self {
            start: PrepareListScheduledPosts {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListScheduledPostsFlow {
    type StartInput = ListScheduledPostsRequest;

    fn flow_type(&self) -> &'static str {
        "RustHootsuiteListScheduledPosts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListScheduledPostsInput, ListScheduledPostsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListScheduledPostsFlow::new(client.list_scheduled_posts())?)
}

#[test]
fn retries_and_returns_list_scheduled_posts() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listScheduledPosts")?;
    let client = provider.client()?;
    let result: ScheduledPostsPage = support::read_once(
        || ListScheduledPostsFlow::new(client.list_scheduled_posts()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
