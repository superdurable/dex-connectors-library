// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_jiguang::{
    ApplicationTags, Client, ListApplicationTagsInput, ListApplicationTagsOperation,
    new_list_application_tags_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "jiguang";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct ApplicationTagsRequest {}

// dex:group group-id:list-application-tags group-label:"ListApplicationTags"
// dex:explanation text:"Complete the Flow with the selected Jiguang result."
struct CompleteListApplicationTags;

impl Step for CompleteListApplicationTags {
    type Input = QueryResult<Option<ApplicationTags>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:jiguang group-label:"Jiguang"
// dex:explanation text:"Map the caller's selection to the Jiguang query."
struct PrepareListApplicationTags {
    query: Arc<QueryStep<ListApplicationTagsInput, ListApplicationTagsOperation>>,
}
impl Step for PrepareListApplicationTags {
    type Input = ApplicationTagsRequest;
    fn execute(&self, _: &mut Context, _request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListApplicationTagsInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListApplicationTagsInput, ListApplicationTagsOperation>,
        >(&self.query, filters))
    }
}

struct ListApplicationTagsFlow {
    start: PrepareListApplicationTags,
    query: Arc<QueryStep<ListApplicationTagsInput, ListApplicationTagsOperation>>,
    complete: CompleteListApplicationTags,
}

impl ListApplicationTagsFlow {
    fn new(operation: ListApplicationTagsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListApplicationTags;
        let config = QueryStepConfig::new(
            "ListApplicationTags",
            StepAnnotations::new(
                "list-application-tags",
                "ListApplicationTags",
                "Read the application tag names in provider order.",
            ),
            operation,
            ConnectionRef::new("jiguang", CONNECTION_NAME),
            |input: &ListApplicationTagsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_application_tags_step(config)?);
        Ok(Self {
            start: PrepareListApplicationTags {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListApplicationTagsFlow {
    type StartInput = ApplicationTagsRequest;

    fn flow_type(&self) -> &'static str {
        "RustJiguangListApplicationTags"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListApplicationTagsInput, ListApplicationTagsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListApplicationTagsFlow::new(
        client.list_application_tags(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listApplicationTags")?;
    let client = fixture.client()?;
    let result: ApplicationTags = support::read_once(
        || ListApplicationTagsFlow::new(client.list_application_tags()),
        ApplicationTagsRequest {},
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
