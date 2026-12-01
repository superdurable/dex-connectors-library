// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Event, GetEventInput, ListEventsInput, ListEventsOutput, QueryFreeBusyInput,
    QueryFreeBusyOutput, generated_definitions, responses,
    transport::{PROVIDER, Response, failure},
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use percent_encoding::{AsciiSet, NON_ALPHANUMERIC, utf8_percent_encode};
use serde_json::json;
use std::{collections::HashSet, sync::Arc};

const LIST: &str = "listEvents";
const GET: &str = "getEvent";
const FREE_BUSY: &str = "queryFreeBusy";
const PATH_SEGMENT: &AsciiSet = &NON_ALPHANUMERIC
    .remove(b'-')
    .remove(b'.')
    .remove(b'_')
    .remove(b'~')
    .remove(b'$')
    .remove(b'&')
    .remove(b'+')
    .remove(b':')
    .remove(b'=')
    .remove(b'@');

impl Client {
    /// Bind the paginated event-list Query.
    pub fn list_events(self: &Arc<Self>) -> ListEventsOperation {
        ListEventsOperation(self.clone())
    }
    /// Bind the event-by-ID Query.
    pub fn get_event(self: &Arc<Self>) -> GetEventOperation {
        GetEventOperation(self.clone())
    }
    /// Bind the multi-calendar availability Query.
    pub fn query_free_busy(self: &Arc<Self>) -> QueryFreeBusyOperation {
        QueryFreeBusyOperation(self.clone())
    }
}

/// List events within a bounded window.
pub struct ListEventsOperation(Arc<Client>);

impl Query for ListEventsOperation {
    type Input = ListEventsInput;
    type Output = ListEventsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListEvents::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_identifier(&input.calendar_id)
            || !responses::valid_window(&input.time_min, &input.time_max)
            || !responses::valid_optional_zone(&input.time_zone)
            || !(0..=250).contains(&input.page_size)
        {
            return defect(LIST);
        }
        let page_size = if input.page_size == 0 {
            50
        } else {
            input.page_size
        };
        let mut parameters = form_urlencoded::Serializer::new(String::new());
        parameters.extend_pairs([
            ("singleEvents", "true"),
            ("orderBy", "startTime"),
            ("showDeleted", "false"),
            ("timeMin", &input.time_min),
            ("timeMax", &input.time_max),
            ("maxResults", &page_size.to_string()),
        ]);
        for (name, value) in [
            ("q", &input.query),
            ("pageToken", &input.page_token),
            ("timeZone", &input.time_zone),
        ] {
            if !value.is_empty() {
                parameters.append_pair(name, value);
            }
        }
        let path = format!(
            "{}/events?{}",
            calendar_path(&input.calendar_id),
            parameters.finish()
        );
        let response = self.0.exchange(call, "GET", &path, None);
        if response.failure.is_some() {
            return failed(call, LIST, response, true);
        }
        let receipt = response.receipt(call, "");
        match responses::events(&response.body, input) {
            Some(output) => QueryAttempt::branch("listed", output, receipt, None),
            None => invalid_response(LIST, receipt),
        }
    }
}

/// Read one Calendar event.
pub struct GetEventOperation(Arc<Client>);

impl Query for GetEventOperation {
    type Input = GetEventInput;
    type Output = Event;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEvent::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_identifier(&input.calendar_id)
            || !valid_identifier(&input.event_id)
            || !responses::valid_optional_zone(&input.time_zone)
        {
            return defect(GET);
        }
        let mut path = event_path(&input.calendar_id, &input.event_id);
        if !input.time_zone.is_empty() {
            let mut parameters = form_urlencoded::Serializer::new(String::new());
            parameters.append_pair("timeZone", &input.time_zone);
            path.push('?');
            path.push_str(&parameters.finish());
        }
        let response = self.0.exchange(call, "GET", &path, None);
        if response.failure.is_some() {
            return failed(call, GET, response, true);
        }
        match responses::event(&response.body, &input.calendar_id) {
            Some(output) => {
                let receipt = response.receipt(call, &output.id);
                QueryAttempt::branch("found", output, receipt, None)
            }
            None => invalid_response(GET, response.receipt(call, "")),
        }
    }
}

/// Query busy intervals for several calendars.
pub struct QueryFreeBusyOperation(Arc<Client>);

impl Query for QueryFreeBusyOperation {
    type Input = QueryFreeBusyInput;
    type Output = QueryFreeBusyOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryFreeBusy::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let mut calendars = HashSet::new();
        if !(1..=50).contains(&input.calendar_ids.len())
            || !input
                .calendar_ids
                .iter()
                .all(|id| valid_identifier(id) && calendars.insert(id))
            || !responses::valid_window(&input.time_min, &input.time_max)
            || !responses::valid_optional_zone(&input.time_zone)
        {
            return defect(FREE_BUSY);
        }
        let items = input
            .calendar_ids
            .iter()
            .map(|id| json!({"id": id}))
            .collect::<Vec<_>>();
        let mut payload =
            json!({"timeMin": input.time_min, "timeMax": input.time_max, "items": items});
        if !input.time_zone.is_empty() {
            payload["timeZone"] = json!(input.time_zone);
        }
        let response = self.0.exchange(
            call,
            "POST",
            "/freeBusy",
            Some(payload.to_string().as_bytes()),
        );
        if response.failure.is_some() {
            return failed(call, FREE_BUSY, response, false);
        }
        let receipt = response.receipt(call, "");
        match responses::free_busy(&response.body, input) {
            Some(output)
                if output
                    .calendars
                    .iter()
                    .any(|calendar| !calendar.errors.is_empty()) =>
            {
                QueryAttempt::branch(
                    "incomplete",
                    output,
                    receipt,
                    Some(failure(
                        FREE_BUSY,
                        FailureKind::ProviderRejection,
                        "Google Calendar could not report availability for every calendar",
                    )),
                )
            }
            Some(output) => QueryAttempt::branch("queried", output, receipt, None),
            None => invalid_response(FREE_BUSY, receipt),
        }
    }
}

/// Build a list-events Step bound to a Google Calendar connection.
pub fn new_list_events_step<I>(
    config: QueryStepConfig<I, ListEventsOperation>,
) -> Result<QueryStep<I, ListEventsOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build a get-event Step bound to a Google Calendar connection.
pub fn new_get_event_step<I>(
    config: QueryStepConfig<I, GetEventOperation>,
) -> Result<QueryStep<I, GetEventOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build a free/busy Step bound to a Google Calendar connection.
pub fn new_query_free_busy_step<I>(
    config: QueryStepConfig<I, QueryFreeBusyOperation>,
) -> Result<QueryStep<I, QueryFreeBusyOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

pub(crate) fn require_provider(provider: &str) -> Result<(), ValidationError> {
    if provider == PROVIDER {
        Ok(())
    } else {
        Err(ValidationError::new(
            "Google Calendar connection provider differs",
        ))
    }
}

pub(crate) fn calendar_path(id: &str) -> String {
    format!("/calendars/{}", utf8_percent_encode(id, PATH_SEGMENT))
}

pub(crate) fn event_path(calendar: &str, event: &str) -> String {
    format!(
        "{}/events/{}",
        calendar_path(calendar),
        utf8_percent_encode(event, PATH_SEGMENT)
    )
}

pub(crate) fn valid_identifier(id: &str) -> bool {
    !id.is_empty() && id.trim() == id
}

fn failed<O: Default>(
    call: &Call<'_>,
    operation: &str,
    response: Response,
    has_not_found: bool,
) -> QueryAttempt<O> {
    let receipt = response.receipt(call, "");
    if has_not_found && matches!(response.status, 404 | 410) && response.branch != "invalidResponse"
    {
        return QueryAttempt::branch(
            "notFound",
            O::default(),
            receipt,
            Some(failure(
                operation,
                FailureKind::NotFound,
                "Google Calendar resource was not found",
            )),
        );
    }
    let problem = failure(
        operation,
        response.failure.expect("failed Google Calendar response"),
        "Google Calendar request could not be completed",
    );
    if response.branch.is_empty() {
        return QueryAttempt::retry(problem, response.retry_after);
    }
    QueryAttempt::branch(response.branch, O::default(), receipt, Some(problem))
}

fn invalid_response<O: Default>(operation: &str, receipt: Receipt) -> QueryAttempt<O> {
    QueryAttempt::branch(
        "invalidResponse",
        O::default(),
        receipt,
        Some(failure(
            operation,
            FailureKind::Protocol,
            "Google Calendar returned invalid data",
        )),
    )
}

fn defect<O: Default>(operation: &str) -> QueryAttempt<O> {
    QueryAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(failure(
            operation,
            FailureKind::Validation,
            "Invalid Google Calendar query input",
        )),
    )
}
