// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_trello::{
    Client, ListCardsInput, ListCardsOperation, ListCardsOutput, new_list_cards_step,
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
    type Input = QueryResult<Option<ListCardsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListCardsFlow {
    query: QueryStep<ListCardsInput, ListCardsOperation>,
    complete: ReturnCards,
}

impl ListCardsFlow {
    fn new(operation: ListCardsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnCards;
        let config = QueryStepConfig::new(
            "ListCards",
            StepAnnotations::new(
                "trello-cards",
                "Trello records",
                "List one page of Trello cards and apply due-date filters.",
            ),
            operation,
            ConnectionRef::new("trello", CONNECTION_NAME),
            |input: &ListCardsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_cards_step(config)?,
            complete,
        })
    }
}

impl Flow for ListCardsFlow {
    type StartInput = ListCardsInput;

    fn flow_type(&self) -> &'static str {
        "RustTrelloListCards"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCardsFlow::new(client.list_cards())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("listCards-due-filter", 0)?;
    let client = fixture.client()?;
    let result: ListCardsOutput =
        support::read_once(|| ListCardsFlow::new(client.list_cards()), fixture.input())?;
    fixture.verify(result);
    Ok(())
}
