// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pinterest::{
    Client, ListBoardSectionPinsInput, ListBoardSectionPinsOperation, PinsPage,
    new_list_board_section_pins_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "pinterest";

// dex:group group-id:pinterest group-label:"Pinterest"
// dex:explanation text:"Return the selected Pinterest resource or page."
struct ReturnResource;

impl Step for ReturnResource {
    type Input = QueryResult<Option<PinsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListBoardSectionPinsFlow {
    query: QueryStep<ListBoardSectionPinsInput, ListBoardSectionPinsOperation>,
    complete: ReturnResource,
}

impl ListBoardSectionPinsFlow {
    fn new(operation: ListBoardSectionPinsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnResource;
        // dex:group group-id:pinterest group-label:"Pinterest"
        // dex:explanation text:"Read the requested Pinterest resource or page."
        let query = new_list_board_section_pins_step(QueryStepConfig::new(
            "ListBoardSectionPins",
            StepAnnotations::new(
                "pinterest",
                "Pinterest",
                "Run the Pinterest listBoardSectionPins query.",
            ),
            operation,
            ConnectionRef::new("pinterest", CONNECTION_NAME),
            |input: &ListBoardSectionPinsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for ListBoardSectionPinsFlow {
    type StartInput = ListBoardSectionPinsInput;

    fn flow_type(&self) -> &'static str {
        "RustPinterestListBoardSectionPins"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListBoardSectionPinsFlow::new(
        client.list_board_section_pins(),
    )?)
}
#[test]
fn verify_pinterest_query_in_dex() {
    support::fixture::verify("listBoardSectionPins-listed", |client, input| {
        let result: PinsPage = support::read_once(
            || ListBoardSectionPinsFlow::new(client.list_board_section_pins()),
            serde_json::from_value(input.clone()).unwrap(),
        )
        .unwrap();
        serde_json::to_value(result).unwrap()
    });
}
