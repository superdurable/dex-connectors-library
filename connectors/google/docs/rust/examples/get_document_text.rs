// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_docs::{
    DocsClient, GetDocumentTextInput, GetDocumentTextOperation, GetDocumentTextOutput,
    new_get_document_text_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "google-docs-policies";

// dex:group group-id:google-docs group-label:"Google Docs resources"
// dex:explanation text:"Return the selected Google Docs resources to the caller."
struct ReturnText;

impl Step for ReturnText {
    type Input = QueryResult<Option<GetDocumentTextOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetDocumentTextFlow {
    query: QueryStep<GetDocumentTextInput, GetDocumentTextOperation>,
    complete: ReturnText,
}

impl GetDocumentTextFlow {
    fn new(operation: GetDocumentTextOperation) -> Result<Self, ValidationError> {
        let complete = ReturnText;
        let config = QueryStepConfig::new(
            "GetDocumentText",
            StepAnnotations::new(
                "google-docs",
                "Google Docs resources",
                "Read the document’s first tab as Markdown or plain text.",
            ),
            operation,
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &GetDocumentTextInput| input.clone(),
            BTreeMap::from([("read".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_document_text_step(config)?,
            complete,
        })
    }
}

impl Flow for GetDocumentTextFlow {
    type StartInput = GetDocumentTextInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleDocsGetDocumentText"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = DocsClient::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetDocumentTextFlow::new(queries.get_document_text())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("get_read")?;
    let queries = provider.client()?;
    let result: GetDocumentTextOutput = support::run_flow(
        || GetDocumentTextFlow::new(queries.get_document_text()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
