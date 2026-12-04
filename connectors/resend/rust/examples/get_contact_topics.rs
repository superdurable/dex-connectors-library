// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactTopicPage, GetContactTopicsInput, GetContactTopicsOperation,
    new_get_contact_topics_step,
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

// dex:group group-id:get-contact-topics group-label:"Get contact topics"
// dex:explanation text:"Return the ContactTopicPage result."
struct ReturnContactTopicPage;

impl Step for ReturnContactTopicPage {
    type Input = QueryResult<Option<ContactTopicPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetContactTopicsFlow {
    query: QueryStep<GetContactTopicsInput, GetContactTopicsOperation>,
    complete: ReturnContactTopicPage,
}

impl GetContactTopicsFlow {
    fn new(operation: GetContactTopicsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactTopicPage;
        let config = QueryStepConfig::new(
            "GetContactTopics",
            StepAnnotations::new(
                "get-contact-topics",
                "Get contact topics",
                "Get contact topics from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetContactTopicsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_contact_topics_step(config)?,
            complete,
        })
    }
}

impl Flow for GetContactTopicsFlow {
    type StartInput = GetContactTopicsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetContactTopics"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetContactTopicsFlow::new(client.get_contact_topics())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactTopicPage>("getContactTopics", |client| {
        GetContactTopicsFlow::new(client.get_contact_topics())
    })
}
