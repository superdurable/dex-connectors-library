// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_youdao::{
    Client, TextTranslation, TranslateTextInput, TranslateTextOperation, new_translate_text_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "youdao";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct TranslateTextRequest {
    text: String,
    source_language: String,
    target_language: String,
}

// dex:group group-id:translate-text group-label:"TranslateText"
// dex:explanation text:"Complete the Flow with the selected Youdao result."
struct CompleteTranslateText;

impl Step for CompleteTranslateText {
    type Input = QueryResult<Option<TextTranslation>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:youdao group-label:"Youdao"
// dex:explanation text:"Map the caller's selection to the Youdao query."
struct PrepareTranslateText {
    query: Arc<QueryStep<TranslateTextInput, TranslateTextOperation>>,
}
impl Step for PrepareTranslateText {
    type Input = TranslateTextRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = TranslateTextInput {
            text: request.text,
            source_language: request.source_language,
            target_language: request.target_language,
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
            ConnectionRef::new("youdao", CONNECTION_NAME),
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
        "RustYoudaoTranslateText"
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
    let result: TextTranslation = support::read_once(
        || TranslateTextFlow::new(client.translate_text()),
        TranslateTextRequest {
            text: "你好，世界".into(),
            source_language: "zh-CHS".into(),
            target_language: "en".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
