// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, ListMeetingsInput, ListMeetingsOperation, MeetingPage, new_list_meetings_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListMeetingsRequest {
    lead_id: String,
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListMeetings;

impl Step for CompleteListMeetings {
    type Input = QueryResult<Option<MeetingPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of meetings from Close."
struct PrepareListMeetings {
    query: Arc<QueryStep<ListMeetingsInput, ListMeetingsOperation>>,
}
impl Step for PrepareListMeetings {
    type Input = ListMeetingsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListMeetingsInput {
            lead_id: input.lead_id,
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListMeetingsInput, ListMeetingsOperation>,
        >(&self.query, query_input))
    }
}

struct ListMeetingsFlow {
    start: PrepareListMeetings,
    query: Arc<QueryStep<ListMeetingsInput, ListMeetingsOperation>>,
    complete: CompleteListMeetings,
}

impl ListMeetingsFlow {
    fn new(operation: ListMeetingsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListMeetings;
        let config = QueryStepConfig::new(
            "ListMeetings",
            StepAnnotations::new(
                "close",
                "ListMeetings",
                "Read a page of meetings from Close.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListMeetingsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_meetings_step(config)?);
        Ok(Self {
            start: PrepareListMeetings {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListMeetingsFlow {
    type StartInput = ListMeetingsRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListMeetings"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListMeetingsInput, ListMeetingsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListMeetingsFlow::new(client.list_meetings())?)
}

#[test]
fn retries_and_returns_list_meetings() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listMeetings")?;
    let client = provider.client()?;
    let result: MeetingPage = support::read_once(
        || ListMeetingsFlow::new(client.list_meetings()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
