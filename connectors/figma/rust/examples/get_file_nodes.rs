// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_figma::{
    Client, FileNodes, GetFileNodesInput, GetFileNodesOperation, new_get_file_nodes_step,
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
// dex:explanation text:"Return the getFileNodes result."
struct ReturnFileNodes;

impl Step for ReturnFileNodes {
    type Input = QueryResult<Option<FileNodes>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetFileNodesFlow {
    query: QueryStep<GetFileNodesInput, GetFileNodesOperation>,
    complete: ReturnFileNodes,
}

impl GetFileNodesFlow {
    fn new(operation: GetFileNodesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnFileNodes;
        let config = QueryStepConfig::new(
            "GetFileNodes",
            StepAnnotations::new(
                "files",
                "Files",
                "Read selected document nodes in a Figma file.",
            ),
            operation,
            ConnectionRef::new("figma", CONNECTION_NAME),
            |input: &GetFileNodesInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_file_nodes_step(config)?,
            complete,
        })
    }
}

impl Flow for GetFileNodesFlow {
    type StartInput = GetFileNodesInput;

    fn flow_type(&self) -> &'static str {
        "RustFigmaGetFileNodes"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetFileNodesFlow::new(client.get_file_nodes())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getFileNodes")?;
    let client = fixture.client()?;
    let result: FileNodes = support::read_once(
        || GetFileNodesFlow::new(client.get_file_nodes()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
