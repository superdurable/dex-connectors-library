// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_miro::{Client, GetBoardInput, GetBoardOperation};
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
    board_id: String,
}

// dex:group group-id:miro-board group-label:"Miro board"
// dex:explanation text:"Read a board identity and name."
struct ReadBoard {
    operation: GetBoardOperation,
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
            &GetBoardInput {
                board_id: input.board_id,
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "found" {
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
        "RustMiroGetBoard"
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
            operation: client.get_board(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_miro::BoardMetadata;
    let fixture = support::fixture::RecordedProviderServer::start("getBoard")?;
    let client = fixture.client()?;
    let result: BoardMetadata = support::read_once(
        || {
            Ok(BoardFlow {
                read: ReadBoard {
                    operation: client.get_board(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
