// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_miro::{Client, ListBoardsInput, ListBoardsOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "miro";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct BoardRequest {
    query: Option<String>,
    offset: i64,
    limit: i64,
}

// dex:group group-id:miro-board group-label:"Miro board"
// dex:explanation text:"Find accessible boards by name or description."
struct ReadBoard {
    operation: ListBoardsOperation,
}

impl Step for ReadBoard {
    type Input = BoardRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("miro", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &ListBoardsInput {
                query: input.query.unwrap_or_default(),
                offset: input.offset,
                limit: input.limit,
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "listed" {
            return Ok(StepDecision::force_fail(format!(
                "Miro read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct BoardFlow {
    read: ReadBoard,
}

impl Flow for BoardFlow {
    type StartInput = BoardRequest;

    fn flow_type(&self) -> &'static str {
        "RustMiroListBoards"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(BoardFlow {
        read: ReadBoard {
            operation: client.list_boards(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_miro::BoardsPage;
    let fixture = support::fixture::RecordedProviderServer::start("listBoards")?;
    let client = fixture.client()?;
    let result: BoardsPage = support::read_once(
        || {
            Ok(BoardFlow {
                read: ReadBoard {
                    operation: client.list_boards(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
