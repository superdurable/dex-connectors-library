// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_niutrans::{
    Client, TranslateTextInput, TranslateTextOperation, TranslateTextOutput,
    new_translate_text_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "niutrans";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct TranslateTextRequest {
    text: String,
    from: String,
    to: String,
}

// dex:group group-id:translate-text group-label:"TranslateText"
// dex:explanation text:"Complete the Flow with the selected NiuTrans result."
struct CompleteTranslateText;

impl Step for CompleteTranslateText {
    type Input = QueryResult<Option<TranslateTextOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:niutrans group-label:"NiuTrans"
// dex:explanation text:"Map the caller's selection to the NiuTrans query."
struct PrepareTranslateText {
    query: Arc<QueryStep<TranslateTextInput, TranslateTextOperation>>,
}
impl Step for PrepareTranslateText {
    type Input = TranslateTextRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = TranslateTextInput {
            text: request.text,
            from: request.from,
            to: request.to,
        };
        Ok(StepDecision::go_to::<
            QueryStep<TranslateTextInput, TranslateTextOperation>,
        >(&self.query, filters))
    }
}

struct TranslateTextFlow {
    start: PrepareTranslateText,
    query: Arc<QueryStep<TranslateTextInput, TranslateTextOperation>>,
    complete: CompleteTranslateText,
}

impl TranslateTextFlow {
    fn new(operation: TranslateTextOperation) -> Result<Self, ValidationError> {
        let complete = CompleteTranslateText;
        let config = QueryStepConfig::new(
            "TranslateText",
            StepAnnotations::new(
                "translate-text",
                "TranslateText",
                "Translate source text between two languages.",
            ),
            operation,
            ConnectionRef::new("niutrans", CONNECTION_NAME),
            |input: &TranslateTextInput| input.clone(),
            BTreeMap::from([("translated".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_translate_text_step(config)?);
        Ok(Self {
            start: PrepareTranslateText {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for TranslateTextFlow {
    type StartInput = TranslateTextRequest;

    fn flow_type(&self) -> &'static str {
        "RustNiuTransTranslateText"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<TranslateTextInput, TranslateTextOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(TranslateTextFlow::new(client.translate_text())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("translateText")?;
    let client = fixture.client()?;
    let result: TranslateTextOutput = support::read_once(
        || TranslateTextFlow::new(client.translate_text()),
        TranslateTextRequest {
            text: "你好。".into(),
            from: "zh".into(),
            to: "en".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
