// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_docs::{
    DocsClient, DocumentEditOutput, ReplaceDocumentTextInput, ReplaceDocumentTextOperation,
    new_replace_document_text_step,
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
struct ReturnText;

impl Step for ReturnText {
    type Input = MutationResult<Option<DocumentEditOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ReplaceDocumentTextFlow {
    edit: MutationStep<ReplaceDocumentTextInput, ReplaceDocumentTextOperation>,
    complete: ReturnText,
}

impl ReplaceDocumentTextFlow {
    fn new(operation: ReplaceDocumentTextOperation) -> Result<Self, ValidationError> {
        let complete = ReturnText;
        let config = MutationStepConfig::new(
            "ReplaceDocumentText",
            StepAnnotations::new(
                "google-docs",
                "Google Docs resources",
                "Replace first-tab content at the required revision.",
            ),
            operation,
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &ReplaceDocumentTextInput| input.clone(),
            BTreeMap::from([("replaced".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            edit: new_replace_document_text_step(config)?,
            complete,
        })
    }
}

impl Flow for ReplaceDocumentTextFlow {
    type StartInput = ReplaceDocumentTextInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleDocsReplaceDocumentText"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.edit).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = DocsClient::from_project(&project, CONNECTION_NAME)?;
    support::serve(ReplaceDocumentTextFlow::new(
        client.replace_document_text(),
    )?)
}

#[test]
fn verify_document_edit() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("replace_placeholders")?;
    let client = provider.client()?;
    let result: DocumentEditOutput = support::run_flow(
        || ReplaceDocumentTextFlow::new(client.replace_document_text()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
