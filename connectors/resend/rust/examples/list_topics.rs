// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListTopicsInput, ListTopicsOperation, TopicPage, new_list_topics_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:list-topics group-label:"List topics"
// dex:explanation text:"Return the TopicPage result."
struct ReturnTopicPage;

impl Step for ReturnTopicPage {
    type Input = QueryResult<Option<TopicPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListTopicsFlow {
    query: QueryStep<ListTopicsInput, ListTopicsOperation>,
    complete: ReturnTopicPage,
}

impl ListTopicsFlow {
    fn new(operation: ListTopicsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTopicPage;
        let config = QueryStepConfig::new(
            "ListTopics",
            StepAnnotations::new("list-topics", "List topics", "List topics from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListTopicsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_topics_step(config)?,
            complete,
        })
    }
}

impl Flow for ListTopicsFlow {
    type StartInput = ListTopicsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListTopics"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTopicsFlow::new(client.list_topics())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TopicPage>("listTopics", |client| {
        ListTopicsFlow::new(client.list_topics())
    })
}
