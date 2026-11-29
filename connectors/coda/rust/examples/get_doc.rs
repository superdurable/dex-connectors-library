// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_coda::{Client, Doc, GetDocInput, GetDocOperation, new_get_doc_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "coda";

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Return the getDoc result."
struct ReturnDoc;

impl Step for ReturnDoc {
    type Input = QueryResult<Option<Doc>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetDocFlow {
    query: QueryStep<GetDocInput, GetDocOperation>,
    complete: ReturnDoc,
}

impl GetDocFlow {
    fn new(operation: GetDocOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDoc;
        let config = QueryStepConfig::new(
            "GetDoc",
            StepAnnotations::new("coda", "Coda", "Read one document identity."),
            operation,
            ConnectionRef::new("coda", CONNECTION_NAME),
            |input: &GetDocInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_doc_step(config)?,
            complete,
        })
    }
}

impl Flow for GetDocFlow {
    type StartInput = GetDocInput;

    fn flow_type(&self) -> &'static str {
        "RustCodaGetDoc"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDocFlow::new(client.get_doc())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getDoc")?;
    let client = fixture.client()?;
    let result: Doc = support::read_once(
        || GetDocFlow::new(client.get_doc()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
