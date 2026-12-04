// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_docs::{
    CreateDocumentInput, CreateDocumentOperation, CreateDocumentOutput, DocsClient,
    new_create_document_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "google-docs-policies";

// dex:group group-id:google-docs group-label:"Google Docs resources"
// dex:explanation text:"Return the selected Google Docs resources to the caller."
struct ReturnCreatedDocument;

impl Step for ReturnCreatedDocument {
    type Input = MutationResult<Option<CreateDocumentOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateDocumentFlow {
    create: MutationStep<CreateDocumentInput, CreateDocumentOperation>,
    complete: ReturnCreatedDocument,
}

impl CreateDocumentFlow {
    fn new(operation: CreateDocumentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCreatedDocument;
        let config = MutationStepConfig::new(
            "CreateDocument",
            StepAnnotations::new(
                "google-docs",
                "Google Docs resources",
                "Create a Drive document and recover a previously accepted upload.",
            ),
            operation,
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &CreateDocumentInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            create: new_create_document_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateDocumentFlow {
    type StartInput = CreateDocumentInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleDocsCreateDocument"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = DocsClient::from_project(&project, CONNECTION_NAME)?;
    support::serve(CreateDocumentFlow::new(client.create_document())?)
}

#[test]
fn recover_document_after_partial_create_response() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("create_created")?;
    let client = provider.client()?;
    let result: CreateDocumentOutput = support::run_flow(
        || CreateDocumentFlow::new(client.create_document()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 4);
    Ok(())
}
