// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pinterest::{
    BoardSectionsPage, Client, ListBoardSectionsInput, ListBoardSectionsOperation,
    new_list_board_sections_step,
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
    type Input = QueryResult<Option<BoardSectionsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListBoardSectionsFlow {
    query: QueryStep<ListBoardSectionsInput, ListBoardSectionsOperation>,
    complete: ReturnResource,
}

impl ListBoardSectionsFlow {
    fn new(operation: ListBoardSectionsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnResource;
        // dex:group group-id:pinterest group-label:"Pinterest"
        // dex:explanation text:"Read the requested Pinterest resource or page."
        let query = new_list_board_sections_step(QueryStepConfig::new(
            "ListBoardSections",
            StepAnnotations::new(
                "pinterest",
                "Pinterest",
                "Run the Pinterest listBoardSections query.",
            ),
            operation,
            ConnectionRef::new("pinterest", CONNECTION_NAME),
            |input: &ListBoardSectionsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for ListBoardSectionsFlow {
    type StartInput = ListBoardSectionsInput;

    fn flow_type(&self) -> &'static str {
        "RustPinterestListBoardSections"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListBoardSectionsFlow::new(client.list_board_sections())?)
}
#[test]
fn verify_pinterest_query_in_dex() {
    support::fixture::verify("listBoardSections-listed", |client, input| {
        let result: BoardSectionsPage = support::read_once(
            || ListBoardSectionsFlow::new(client.list_board_sections()),
            serde_json::from_value(input.clone()).unwrap(),
        )
        .unwrap();
        serde_json::to_value(result).unwrap()
    });
}
