// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_microsoft_outlook_mail::{Client, SearchMessagesInput, SearchMessagesOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "outlook-mail-support";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct SearchMessagesRequest {
    folder: Option<String>,
    from: Option<String>,
    subject_contains: Option<String>,
    received_after: Option<String>,
    received_before: Option<String>,
    is_unread: Option<bool>,
    limit: Option<i32>,
    page_cursor: Option<String>,
}

// dex:group group-id:outlook-mail group-label:"Outlook Mail"
// dex:explanation text:"Search one Outlook Mail folder for matching message summaries."
struct SearchMail {
    operation: SearchMessagesOperation,
}

impl Step for SearchMail {
    type Input = SearchMessagesRequest;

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
            &SearchMessagesInput {
                folder: input.folder.unwrap_or_default(),
                from: input.from.unwrap_or_default(),
                subject_contains: input.subject_contains.unwrap_or_default(),
                received_after: input.received_after,
                received_before: input.received_before,
                is_unread: input.is_unread.unwrap_or_default(),
                limit: input.limit.unwrap_or_default(),
                page_cursor: input.page_cursor.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "searched" {
            return Ok(StepDecision::force_fail(format!(
                "Outlook Mail read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchMessagesFlow {
    read: SearchMail,
}

impl Flow for SearchMessagesFlow {
    type StartInput = SearchMessagesRequest;

    fn flow_type(&self) -> &'static str {
        "RustOutlookMailSearchMessages"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchMessagesFlow {
        read: SearchMail {
            operation: client.search_messages(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_microsoft_outlook_mail::SearchMessagesOutput;
    let fixture =
        support::fixture::RecordedProviderServer::start("searchMessages-searched", false, None)?;
    let client = fixture.client()?;
    let result: SearchMessagesOutput = support::run_flow_once(
        || {
            Ok(SearchMessagesFlow {
                read: SearchMail {
                    operation: client.search_messages(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
