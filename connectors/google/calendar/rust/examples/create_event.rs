// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_google_calendar::{
    Client, CreateEventInput, CreateEventOperation, EventAttendeeInput, EventDateTime,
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
struct CreateEventRequest {
    calendar_id: String,
    event_id: Option<String>,
    summary: String,
    description: Option<String>,
    start: EventBoundary,
    end: EventBoundary,
    attendees: Option<Vec<Guest>>,
    request_conference: Option<bool>,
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

impl From<CreateEventRequest> for CreateEventInput {
    fn from(request: CreateEventRequest) -> Self {
        Self {
            calendar_id: request.calendar_id,
            event_id: request.event_id.unwrap_or_default(),
            summary: request.summary,
            description: request.description.unwrap_or_default(),
            start: request.start.into(),
            end: request.end.into(),
            attendees: request
                .attendees
                .map(|guests| guests.into_iter().map(Into::into).collect())
                .unwrap_or_default(),
            request_conference: request.request_conference.unwrap_or_default(),
            send_updates: request.send_updates.unwrap_or_default(),
        }
    }
}

// dex:group group-id:google-calendar group-label:"Google Calendar"
// dex:explanation text:"Create a Google Calendar event under a stable ID."
struct CalendarMutation {
    operation: CreateEventOperation,
}

impl Step for CalendarMutation {
    type Input = CreateEventRequest;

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
        if result.branch != "created" {
            return Ok(StepDecision::force_fail(format!(
                "Google Calendar selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateEventFlow {
    write: CalendarMutation,
}

impl Flow for CreateEventFlow {
    type StartInput = CreateEventRequest;

    fn flow_type(&self) -> &'static str {
        "RustGoogleCalendarCreateEvent"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateEventFlow {
        write: CalendarMutation {
            operation: client.create_event(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn recovers_a_write_without_dispatching_it_again() -> Result<(), Box<dyn Error>> {
    use dex_connector_google_calendar::CreateEventOutput;
    let fixture = support::fixture::RecordedProviderServer::start("createEvent")?;
    let client = fixture.client()?;
    let result: CreateEventOutput = support::run_flow_once(
        || {
            Ok(CreateEventFlow {
                write: CalendarMutation {
                    operation: client.create_event(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert!(result.was_already_created);
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
