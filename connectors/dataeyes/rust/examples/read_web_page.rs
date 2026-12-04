// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_dataeyes::{
    Client, ReadWebPageInput, ReadWebPageOperation, ReadWebPageOutput, new_read_web_page_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "dataeyes";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct WebPageRequest {
    url: String,
}

// dex:group group-id:read-web-page group-label:"ReadWebPage"
// dex:explanation text:"Complete the Flow with the selected DataEyes result."
struct CompleteReadWebPage;

impl Step for CompleteReadWebPage {
    type Input = QueryResult<Option<ReadWebPageOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:dataeyes group-label:"DataEyes"
// dex:explanation text:"Map the caller's selection to the DataEyes query."
struct PrepareReadWebPage {
    query: Arc<QueryStep<ReadWebPageInput, ReadWebPageOperation>>,
}
impl Step for PrepareReadWebPage {
    type Input = WebPageRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ReadWebPageInput { url: request.url };
        Ok(StepDecision::go_to::<
            QueryStep<ReadWebPageInput, ReadWebPageOperation>,
        >(&self.query, filters))
    }
}

struct ReadWebPageFlow {
    start: PrepareReadWebPage,
    query: Arc<QueryStep<ReadWebPageInput, ReadWebPageOperation>>,
    complete: CompleteReadWebPage,
}

impl ReadWebPageFlow {
    fn new(operation: ReadWebPageOperation) -> Result<Self, ValidationError> {
        let complete = CompleteReadWebPage;
        let config = QueryStepConfig::new(
            "ReadWebPage",
            StepAnnotations::new(
                "read-web-page",
                "ReadWebPage",
                "Read a public HTTPS page as Markdown.",
            ),
            operation,
            ConnectionRef::new("dataeyes", CONNECTION_NAME),
            |input: &ReadWebPageInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_read_web_page_step(config)?);
        Ok(Self {
            start: PrepareReadWebPage {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ReadWebPageFlow {
    type StartInput = WebPageRequest;

    fn flow_type(&self) -> &'static str {
        "RustDataEyesReadWebPage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ReadWebPageInput, ReadWebPageOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ReadWebPageFlow::new(client.read_web_page())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("readWebPage")?;
    let client = fixture.client()?;
    let result: ReadWebPageOutput = support::read_once(
        || ReadWebPageFlow::new(client.read_web_page()),
        WebPageRequest {
            url: "https://example.com".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
