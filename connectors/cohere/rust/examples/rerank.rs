// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_cohere::{Client, RerankInput, RerankOperation, RerankOutput, new_rerank_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "cohere";

// dex:group group-id:cohere group-label:"Cohere"
// dex:explanation text:"Return the rerank result."
struct ReturnRerankOutput;

impl Step for ReturnRerankOutput {
    type Input = QueryResult<Option<RerankOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct RerankFlow {
    query: QueryStep<RerankInput, RerankOperation>,
    complete: ReturnRerankOutput,
}

impl RerankFlow {
    fn new(operation: RerankOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRerankOutput;
        let config = QueryStepConfig::new(
            "Rerank",
            StepAnnotations::new(
                "cohere",
                "Cohere",
                "Rank the documents by relevance to the query.",
            ),
            operation,
            ConnectionRef::new("cohere", CONNECTION_NAME),
            |input: &RerankInput| input.clone(),
            BTreeMap::from([("ranked".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_rerank_step(config)?,
            complete,
        })
    }
}

impl Flow for RerankFlow {
    type StartInput = RerankInput;

    fn flow_type(&self) -> &'static str {
        "RustCohereRerank"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(RerankFlow::new(client.rerank())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("rerank")?;
    let client = fixture.client()?;
    let result: RerankOutput = support::read_once(
        || RerankFlow::new(client.rerank()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
