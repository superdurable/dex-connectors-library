// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_outlook_mail::{
    Client, SetMessageFlagsInput, SetMessageFlagsOperation,
};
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
struct SetMessageFlagsRequest {
    message_id: String,
    is_read: Option<bool>,
    flag_status: Option<String>,
    categories: Option<Vec<String>>,
}

// dex:group group-id:outlook-mail group-label:"Outlook Mail"
// dex:explanation text:"Set the read state, follow-up flag, or categories on an Outlook Mail message."
struct UpdateMailbox {
    operation: SetMessageFlagsOperation,
}

impl Step for UpdateMailbox {
    type Input = SetMessageFlagsRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("microsoft", CONNECTION_NAME),
            &SetMessageFlagsInput {
                message_id: input.message_id,
                is_read: input.is_read,
                flag_status: input.flag_status,
                categories: input.categories,
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "updated" {
            return Ok(StepDecision::force_fail(format!(
                "Outlook Mail mutation selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SetMessageFlagsFlow {
    write: UpdateMailbox,
}

impl Flow for SetMessageFlagsFlow {
    type StartInput = SetMessageFlagsRequest;

    fn flow_type(&self) -> &'static str {
        "RustOutlookMailSetMessageFlags"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SetMessageFlagsFlow {
        write: UpdateMailbox {
            operation: client.set_message_flags(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn reads_back_the_change_after_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_outlook_mail::MessageFlags;
    let fixture = support::fixture::RecordedProviderServer::start(
        "setMessageFlags-updated-python",
        false,
        Some("setMessageFlags-already-applied-python"),
    )?;
    let client = fixture.client()?;
    let result: MessageFlags = support::run_flow_once(
        || {
            Ok(SetMessageFlagsFlow {
                write: UpdateMailbox {
                    operation: client.set_message_flags(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
