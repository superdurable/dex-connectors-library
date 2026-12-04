// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_figma::{Client, File, GetFileInput, GetFileOperation, new_get_file_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "figma";

// dex:group group-id:files group-label:"Files"
// dex:explanation text:"Return the getFile result."
struct ReturnFile;

impl Step for ReturnFile {
    type Input = QueryResult<Option<File>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetFileFlow {
    query: QueryStep<GetFileInput, GetFileOperation>,
    complete: ReturnFile,
}

impl GetFileFlow {
    fn new(operation: GetFileOperation) -> Result<Self, ValidationError> {
        let complete = ReturnFile;
        let config = QueryStepConfig::new(
            "GetFile",
            StepAnnotations::new("files", "Files", "Read a Figma file and its document tree."),
            operation,
            ConnectionRef::new("figma", CONNECTION_NAME),
            |input: &GetFileInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_file_step(config)?,
            complete,
        })
    }
}

impl Flow for GetFileFlow {
    type StartInput = GetFileInput;

    fn flow_type(&self) -> &'static str {
        "RustFigmaGetFile"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetFileFlow::new(client.get_file())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getFile")?;
    let client = fixture.client()?;
    let result: File = support::read_once(
        || GetFileFlow::new(client.get_file()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
