// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pinterest::{
    BoardsPage, Client, ListBoardsInput, ListBoardsOperation, new_list_boards_step,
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
    type Input = QueryResult<Option<BoardsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListBoardsFlow {
    query: QueryStep<ListBoardsInput, ListBoardsOperation>,
    complete: ReturnResource,
}

impl ListBoardsFlow {
    fn new(operation: ListBoardsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnResource;
        // dex:group group-id:pinterest group-label:"Pinterest"
        // dex:explanation text:"Read the requested Pinterest resource or page."
        let query = new_list_boards_step(QueryStepConfig::new(
            "ListBoards",
            StepAnnotations::new(
                "pinterest",
                "Pinterest",
                "Run the Pinterest listBoards query.",
            ),
            operation,
            ConnectionRef::new("pinterest", CONNECTION_NAME),
            |input: &ListBoardsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for ListBoardsFlow {
    type StartInput = ListBoardsInput;

    fn flow_type(&self) -> &'static str {
        "RustPinterestListBoards"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListBoardsFlow::new(client.list_boards())?)
}
#[test]
fn verify_pinterest_query_in_dex() {
    support::fixture::verify("listBoards-listed", |client, input| {
        let result: BoardsPage = support::read_once(
            || ListBoardsFlow::new(client.list_boards()),
            serde_json::from_value(input.clone()).unwrap(),
        )
        .unwrap();
        serde_json::to_value(result).unwrap()
    });
}
