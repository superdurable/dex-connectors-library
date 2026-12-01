// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_outlook_mail::{Client, SendMessageInput, SendMessageOperation};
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
struct SendMessageRequest {
    to: Vec<String>,
    cc: Option<Vec<String>>,
    bcc: Option<Vec<String>>,
    reply_to: Option<Vec<String>>,
    subject: String,
    text: String,
}

// dex:group group-id:outlook-mail group-label:"Outlook Mail"
// dex:explanation text:"Send a new plain-text Outlook Mail message."
struct DeliverMessage {
    operation: SendMessageOperation,
}

impl Step for DeliverMessage {
    type Input = SendMessageRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("microsoft", CONNECTION_NAME),
            &SendMessageInput {
                to: input.to,
                cc: input.cc.unwrap_or_default(),
                bcc: input.bcc.unwrap_or_default(),
                reply_to: input.reply_to.unwrap_or_default(),
                subject: input.subject,
                text: input.text,
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "sent" {
            return Ok(StepDecision::force_fail(format!(
                "Outlook Mail mutation selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SendMessageFlow {
    write: DeliverMessage,
}

impl Flow for SendMessageFlow {
    type StartInput = SendMessageRequest;

    fn flow_type(&self) -> &'static str {
        "RustOutlookMailSendMessage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SendMessageFlow {
        write: DeliverMessage {
            operation: client.send_message(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn recovers_the_sent_copy_after_a_lost_dispatch_response_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_outlook_mail::SentMessage;
    let fixture = support::fixture::RecordedProviderServer::start(
        "sendMessage-dispatched-confirmed",
        false,
        None,
    )?;
    let client = fixture.client()?;
    let result: SentMessage = support::run_flow_once(
        || {
            Ok(SendMessageFlow {
                write: DeliverMessage {
                    operation: client.send_message(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    fixture.assert_output(serde_json::to_value(result)?);
    fixture.verify();
    Ok(())
}
