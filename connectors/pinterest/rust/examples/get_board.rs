// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pinterest::{
    Board, Client, GetBoardInput, GetBoardOperation, new_get_board_step,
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
    type Input = QueryResult<Option<Board>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetBoardFlow {
    query: QueryStep<GetBoardInput, GetBoardOperation>,
    complete: ReturnResource,
}

impl GetBoardFlow {
    fn new(operation: GetBoardOperation) -> Result<Self, ValidationError> {
        let complete = ReturnResource;
        // dex:group group-id:pinterest group-label:"Pinterest"
        // dex:explanation text:"Read the requested Pinterest resource or page."
        let query = new_get_board_step(QueryStepConfig::new(
            "GetBoard",
            StepAnnotations::new(
                "pinterest",
                "Pinterest",
                "Run the Pinterest getBoard query.",
            ),
            operation,
            ConnectionRef::new("pinterest", CONNECTION_NAME),
            |input: &GetBoardInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for GetBoardFlow {
    type StartInput = GetBoardInput;

    fn flow_type(&self) -> &'static str {
        "RustPinterestGetBoard"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetBoardFlow::new(client.get_board())?)
}
#[test]
fn verify_pinterest_query_in_dex() {
    support::fixture::verify("getBoard-found", |client, input| {
        let result: Board = support::read_once(
            || GetBoardFlow::new(client.get_board()),
            serde_json::from_value(input.clone()).unwrap(),
        )
        .unwrap();
        serde_json::to_value(result).unwrap()
    });
}
