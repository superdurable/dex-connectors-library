// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_figma::{
    Client, FileComments, GetFileCommentsInput, GetFileCommentsOperation,
    new_get_file_comments_step,
};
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
// dex:explanation text:"Return the getFileComments result."
struct ReturnFileComments;

impl Step for ReturnFileComments {
    type Input = QueryResult<Option<FileComments>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetFileCommentsFlow {
    query: QueryStep<GetFileCommentsInput, GetFileCommentsOperation>,
    complete: ReturnFileComments,
}

impl GetFileCommentsFlow {
    fn new(operation: GetFileCommentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnFileComments;
        let config = QueryStepConfig::new(
            "GetFileComments",
            StepAnnotations::new("files", "Files", "List comments on a Figma file."),
            operation,
            ConnectionRef::new("figma", CONNECTION_NAME),
            |input: &GetFileCommentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_file_comments_step(config)?,
            complete,
        })
    }
}

impl Flow for GetFileCommentsFlow {
    type StartInput = GetFileCommentsInput;

    fn flow_type(&self) -> &'static str {
        "RustFigmaGetFileComments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetFileCommentsFlow::new(client.get_file_comments())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getFileComments")?;
    let client = fixture.client()?;
    let result: FileComments = support::read_once(
        || GetFileCommentsFlow::new(client.get_file_comments()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
