// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_google_calendar::{Client, GetEventInput, GetEventOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "google-calendar-scheduler";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct GetEventRequest {
    calendar_id: String,
    event_id: String,
    time_zone: Option<String>,
}

// dex:group group-id:google-calendar group-label:"Google Calendar"
// dex:explanation text:"Read one Google Calendar event by ID."
struct CalendarQuery {
    operation: GetEventOperation,
}

impl Step for CalendarQuery {
    type Input = GetEventRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let call = attempt
            .new_call(
                ConnectionRef::new("google", CONNECTION_NAME),
                self.operation.definition().operation,
            )
            .map_err(HandlerError::from_error)?;
        let result = run_query(
            &self.operation,
            &call,
            &GetEventInput {
                calendar_id: input.calendar_id,
                event_id: input.event_id,
                time_zone: input.time_zone.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "found" {
            return Ok(StepDecision::force_fail(format!(
                "Google Calendar read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEventFlow {
    read: CalendarQuery,
}

impl Flow for GetEventFlow {
    type StartInput = GetEventRequest;

    fn flow_type(&self) -> &'static str {
        "RustGoogleCalendarGetEvent"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEventFlow {
        read: CalendarQuery {
            operation: client.get_event(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_google_calendar::Event;
    let fixture = support::fixture::RecordedProviderServer::start("getEvent")?;
    let client = fixture.client()?;
    let result: Event = support::run_flow_once(
        || {
            Ok(GetEventFlow {
                read: CalendarQuery {
                    operation: client.get_event(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
