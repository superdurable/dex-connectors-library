// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_qihoo360::{
    Client, GenerateTextInput, GenerateTextOperation, GenerateTextOutput, new_generate_text_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "qihoo360";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct TextGenerationRequest {
    prompt: String,
    #[serde(default)]
    max_output_tokens: i64,
}

// dex:group group-id:generate-text group-label:"GenerateText"
// dex:explanation text:"Complete the Flow with the selected Qihoo360 result."
struct CompleteGenerateText;

impl Step for CompleteGenerateText {
    type Input = QueryResult<Option<GenerateTextOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:qihoo360 group-label:"Qihoo360"
// dex:explanation text:"Map the caller's selection to the Qihoo360 query."
struct PrepareGenerateText {
    query: Arc<QueryStep<GenerateTextInput, GenerateTextOperation>>,
}
impl Step for PrepareGenerateText {
    type Input = TextGenerationRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GenerateTextInput {
            prompt: request.prompt,
            max_output_tokens: request.max_output_tokens,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GenerateTextInput, GenerateTextOperation>,
        >(&self.query, filters))
    }
}

struct GenerateTextFlow {
    start: PrepareGenerateText,
    query: Arc<QueryStep<GenerateTextInput, GenerateTextOperation>>,
    complete: CompleteGenerateText,
}

impl GenerateTextFlow {
    fn new(operation: GenerateTextOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGenerateText;
        let config = QueryStepConfig::new(
            "GenerateText",
            StepAnnotations::new(
                "generate-text",
                "GenerateText",
                "Generate a bounded text response from Qihoo360.",
            ),
            operation,
            ConnectionRef::new("qihoo360", CONNECTION_NAME),
            |input: &GenerateTextInput| input.clone(),
            BTreeMap::from([("generated".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_generate_text_step(config)?);
        Ok(Self {
            start: PrepareGenerateText {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GenerateTextFlow {
    type StartInput = TextGenerationRequest;

    fn flow_type(&self) -> &'static str {
        "RustQihoo360GenerateText"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GenerateTextInput, GenerateTextOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GenerateTextFlow::new(client.generate_text())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::CompletionFixture::start("generateText")?;
    let client = fixture.client()?;
    let result: GenerateTextOutput = support::read_once(
        || GenerateTextFlow::new(client.generate_text()),
        TextGenerationRequest {
            prompt: "Explain a deployment checkpoint.".into(),
            max_output_tokens: 256,
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
