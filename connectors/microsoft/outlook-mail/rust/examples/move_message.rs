// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_outlook_mail::{Client, MoveMessageInput, MoveMessageOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Mutation, StepAttempt, dex_retry_error, run_step_mutation,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "outlook-mail-support";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct MoveMessageRequest {
    message_id: String,
    destination_folder: String,
}

// dex:group group-id:outlook-mail group-label:"Outlook Mail"
// dex:explanation text:"Move an Outlook Mail message to an existing folder."
struct UpdateMailbox {
    operation: MoveMessageOperation,
}

impl Step for UpdateMailbox {
    type Input = MoveMessageRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("microsoft", CONNECTION_NAME),
            &MoveMessageInput {
                message_id: input.message_id,
                destination_folder: input.destination_folder,
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "moved" {
            return Ok(StepDecision::force_fail(format!(
                "Outlook Mail mutation selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct MoveMessageFlow {
    write: UpdateMailbox,
}

impl Flow for MoveMessageFlow {
    type StartInput = MoveMessageRequest;

    fn flow_type(&self) -> &'static str {
        "RustOutlookMailMoveMessage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(MoveMessageFlow {
        write: UpdateMailbox {
            operation: client.move_message(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn reads_back_the_change_after_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_outlook_mail::MovedMessage;
    let fixture = support::fixture::RecordedProviderServer::start(
        "moveMessage-moved",
        false,
        Some("moveMessage-alreadyMoved"),
    )?;
    let client = fixture.client()?;
    let result: MovedMessage = support::run_flow_once(
        || {
            Ok(MoveMessageFlow {
                write: UpdateMailbox {
                    operation: client.move_message(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
