// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_google_calendar::{Client, QueryFreeBusyInput, QueryFreeBusyOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerError, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{ConnectionRef, Query, StepAttempt, dex_retry_error, run_query};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "google-calendar-scheduler";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct QueryFreeBusyRequest {
    calendar_ids: Vec<String>,
    time_min: String,
    time_max: String,
    time_zone: Option<String>,
}

// dex:group group-id:google-calendar group-label:"Google Calendar"
// dex:explanation text:"Read busy ranges for the requested Google calendars."
struct CalendarQuery {
    operation: QueryFreeBusyOperation,
}

impl Step for CalendarQuery {
    type Input = QueryFreeBusyRequest;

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
            &QueryFreeBusyInput {
                calendar_ids: input.calendar_ids,
                time_min: input.time_min,
                time_max: input.time_max,
                time_zone: input.time_zone.unwrap_or_default(),
            },
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "queried" {
            return Ok(StepDecision::force_fail(format!(
                "Google Calendar read selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct QueryFreeBusyFlow {
    read: CalendarQuery,
}

impl Flow for QueryFreeBusyFlow {
    type StartInput = QueryFreeBusyRequest;

    fn flow_type(&self) -> &'static str {
        "RustGoogleCalendarQueryFreeBusy"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.read)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryFreeBusyFlow {
        read: CalendarQuery {
            operation: client.query_free_busy(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_google_calendar::QueryFreeBusyOutput;
    let fixture = support::fixture::RecordedProviderServer::start("queryFreeBusy")?;
    let client = fixture.client()?;
    let result: QueryFreeBusyOutput = support::run_flow_once(
        || {
            Ok(QueryFreeBusyFlow {
                read: CalendarQuery {
                    operation: client.query_free_busy(),
                },
            })
        },
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
