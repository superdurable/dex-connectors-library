// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_docs::{
    AppendTextInput, AppendTextOperation, DocsClient, DocumentEditOutput, new_append_text_step,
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

struct AppendTextFlow {
    edit: MutationStep<AppendTextInput, AppendTextOperation>,
    complete: ReturnText,
}

impl AppendTextFlow {
    fn new(operation: AppendTextOperation) -> Result<Self, ValidationError> {
        let complete = ReturnText;
        let config = MutationStepConfig::new(
            "AppendText",
            StepAnnotations::new(
                "google-docs",
                "Google Docs resources",
                "Append plain paragraphs at the required revision.",
            ),
            operation,
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &AppendTextInput| input.clone(),
            BTreeMap::from([("appended".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            edit: new_append_text_step(config)?,
            complete,
        })
    }
}

impl Flow for AppendTextFlow {
    type StartInput = AppendTextInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleDocsAppendText"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.edit).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = DocsClient::from_project(&project, CONNECTION_NAME)?;
    support::serve(AppendTextFlow::new(client.append_text())?)
}

#[test]
fn verify_document_edit() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("append_appended")?;
    let client = provider.client()?;
    let result: DocumentEditOutput = support::run_flow(
        || AppendTextFlow::new(client.append_text()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 3);
    Ok(())
}
