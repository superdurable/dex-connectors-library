// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_google_calendar::{
    Client, EventAttendeeInput, EventDateTime, UpdateEventInput, UpdateEventOperation,
};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Mutation, StepAttempt, dex_retry_error, run_step_mutation,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "google-calendar-scheduler";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct UpdateEventRequest {
    calendar_id: String,
    event_id: String,
    summary: Option<String>,
    description: Option<String>,
    start: Option<EventBoundary>,
    end: Option<EventBoundary>,
    attendees: Option<Vec<Guest>>,

    send_updates: Option<String>,
}

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct EventBoundary {
    date: Option<String>,
    date_time: Option<String>,
    time_zone: Option<String>,
}

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct Guest {
    email: String,
    is_optional: Option<bool>,
}

impl From<EventBoundary> for EventDateTime {
    fn from(boundary: EventBoundary) -> Self {
        Self {
            date: boundary.date.unwrap_or_default(),
            date_time: boundary.date_time.unwrap_or_default(),
            time_zone: boundary.time_zone.unwrap_or_default(),
        }
    }
}

impl From<Guest> for EventAttendeeInput {
    fn from(guest: Guest) -> Self {
        Self {
            email: guest.email,
            is_optional: guest.is_optional.unwrap_or_default(),
        }
    }
}

impl From<UpdateEventRequest> for UpdateEventInput {
    fn from(request: UpdateEventRequest) -> Self {
        Self {
            calendar_id: request.calendar_id,
            event_id: request.event_id,
            summary: request.summary,
            description: request.description,
            start: request.start.map(Into::into),
            end: request.end.map(Into::into),
            attendees: request
                .attendees
                .map(|guests| guests.into_iter().map(Into::into).collect()),

            send_updates: request.send_updates.unwrap_or_default(),
        }
    }
}

// dex:group group-id:google-calendar group-label:"Google Calendar"
// dex:explanation text:"Patch a Google Calendar event using the ETag from the read."
struct CalendarMutation {
    operation: UpdateEventOperation,
}

impl Step for CalendarMutation {
    type Input = UpdateEventRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("google", CONNECTION_NAME),
            &input.into(),
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "updated" {
            return Ok(StepDecision::force_fail(format!(
                "Google Calendar selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateEventFlow {
    write: CalendarMutation,
}

impl Flow for UpdateEventFlow {
    type StartInput = UpdateEventRequest;

    fn flow_type(&self) -> &'static str {
        "RustGoogleCalendarUpdateEvent"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateEventFlow {
        write: CalendarMutation {
            operation: client.update_event(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn recovers_a_write_without_dispatching_it_again() -> Result<(), Box<dyn Error>> {
    use dex_connector_google_calendar::UpdateEventOutput;
    let fixture = support::fixture::RecordedProviderServer::start("updateEvent")?;
    let client = fixture.client()?;
    let result: UpdateEventOutput = support::run_flow_once(
        || {
            Ok(UpdateEventFlow {
                write: CalendarMutation {
                    operation: client.update_event(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert!(result.was_already_applied);
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
