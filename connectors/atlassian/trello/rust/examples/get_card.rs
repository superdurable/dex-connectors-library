// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_trello::{
    Card, Client, GetCardInput, GetCardOperation, new_get_card_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "trello";

// dex:group group-id:trello-cards group-label:"Trello records"
// dex:explanation text:"Return the card data provided by the Trello query."
struct ReturnCards;

impl Step for ReturnCards {
    type Input = QueryResult<Option<Card>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetCardFlow {
    query: QueryStep<GetCardInput, GetCardOperation>,
    complete: ReturnCards,
}

impl GetCardFlow {
    fn new(operation: GetCardOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCards;
        let config = QueryStepConfig::new(
            "GetCard",
            StepAnnotations::new(
                "trello-cards",
                "Trello records",
                "Read one Trello card with its members and workflow list.",
            ),
            operation,
            ConnectionRef::new("trello", CONNECTION_NAME),
            |input: &GetCardInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_card_step(config)?,
            complete,
        })
    }
}

impl Flow for GetCardFlow {
    type StartInput = GetCardInput;

    fn flow_type(&self) -> &'static str {
        "RustTrelloGetCard"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCardFlow::new(client.get_card())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("getCard-success", 0)?;
    let client = fixture.client()?;
    let result: Card = support::read_once(|| GetCardFlow::new(client.get_card()), fixture.input())?;
    fixture.verify(result);
    Ok(())
}
