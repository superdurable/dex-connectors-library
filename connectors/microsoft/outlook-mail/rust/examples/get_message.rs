// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_outlook_mail::{Client, GetMessageInput, GetMessageOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "outlook-mail-support";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct GetMessageRequest {
    message_id: String,
}

// dex:group group-id:outlook-mail group-label:"Outlook Mail"
// dex:explanation text:"Read an Outlook Mail message and its attachment metadata."
struct ReadMessage {
    operation: GetMessageOperation,
}

impl Step for ReadMessage {
    type Input = GetMessageRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("microsoft", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &GetMessageInput {
                message_id: input.message_id,
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "found" {
            return Ok(StepDecision::force_fail(format!(
                "Outlook Mail read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetMessageFlow {
    read: ReadMessage,
}

impl Flow for GetMessageFlow {
    type StartInput = GetMessageRequest;

    fn flow_type(&self) -> &'static str {
        "RustOutlookMailGetMessage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetMessageFlow {
        read: ReadMessage {
            operation: client.get_message(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_outlook_mail::Message;
    let fixture =
        support::fixture::RecordedProviderServer::start("getMessage-attachments", true, None)?;
    let client = fixture.client()?;
    let result: Message = support::run_flow_once(
        || {
            Ok(GetMessageFlow {
                read: ReadMessage {
                    operation: client.get_message(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
