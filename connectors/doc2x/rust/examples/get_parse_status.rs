// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_doc2x::{
    Client, GetParseStatusInput, GetParseStatusOperation, GetParseStatusOutput,
    new_get_parse_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "doc2x";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ParseStatusRequest {
    uid: String,
}

// dex:group group-id:get-parse-status group-label:"GetParseStatus"
// dex:explanation text:"Complete the Flow with the selected Doc2X result."
struct CompleteGetParseStatus;

impl Step for CompleteGetParseStatus {
    type Input = QueryResult<Option<GetParseStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:doc2x group-label:"Doc2X"
// dex:explanation text:"Map the caller's selection to the Doc2X query."
struct PrepareGetParseStatus {
    query: Arc<QueryStep<GetParseStatusInput, GetParseStatusOperation>>,
}
impl Step for PrepareGetParseStatus {
    type Input = ParseStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetParseStatusInput { uid: request.uid };
        Ok(StepDecision::go_to::<
            QueryStep<GetParseStatusInput, GetParseStatusOperation>,
        >(&self.query, filters))
    }
}

struct GetParseStatusFlow {
    start: PrepareGetParseStatus,
    query: Arc<QueryStep<GetParseStatusInput, GetParseStatusOperation>>,
    complete: CompleteGetParseStatus,
}

impl GetParseStatusFlow {
    fn new(operation: GetParseStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetParseStatus;
        let config = QueryStepConfig::new(
            "GetParseStatus",
            StepAnnotations::new(
                "get-parse-status",
                "GetParseStatus",
                "Read the status of an existing PDF parsing task.",
            ),
            operation,
            ConnectionRef::new("doc2x", CONNECTION_NAME),
            |input: &GetParseStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_parse_status_step(config)?);
        Ok(Self {
            start: PrepareGetParseStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetParseStatusFlow {
    type StartInput = ParseStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustDoc2XGetParseStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetParseStatusInput, GetParseStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetParseStatusFlow::new(client.get_parse_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getParseStatus")?;
    let client = fixture.client()?;
    let result: GetParseStatusOutput = support::read_once(
        || GetParseStatusFlow::new(client.get_parse_status()),
        ParseStatusRequest {
            uid: "task-123".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
