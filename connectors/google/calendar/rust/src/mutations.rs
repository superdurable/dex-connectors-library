// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, CreateEventInput, CreateEventOutput, Event, EventAttendeeInput, EventDateTime,
    UpdateEventInput, UpdateEventOutput, generated_definitions,
    queries::{calendar_path, event_path, require_provider, valid_identifier},
    responses,
    transport::{Response, failure},
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde_json::{Map, Value, json};
use std::{collections::HashSet, sync::Arc};

const CREATE: &str = "createEvent";
const UPDATE: &str = "updateEvent";

impl Client {
    /// Bind the stable-ID event creation Mutation.
    pub fn create_event(self: &Arc<Self>) -> CreateEventOperation {
        CreateEventOperation(self.clone())
    }

    /// Bind the conditional event patch Mutation.
    pub fn update_event(self: &Arc<Self>) -> UpdateEventOperation {
        UpdateEventOperation(self.clone())
    }
}

/// Create an event, recovering a missing write response by reading its stable ID.
pub struct CreateEventOperation(Arc<Client>);

impl Mutation for CreateEventOperation {
    type Input = CreateEventInput;
    type Output = CreateEventOutput;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateEvent::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, input: &Self::Input) -> IdempotencyKey {
        if input.event_id.is_empty() {
            IdempotencyKey::new(call_id.as_str().replace('-', ""))
        } else {
            IdempotencyKey::new(&input.event_id)
        }
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let id = call.idempotency_key.as_str();
        if !valid_identifier(&input.calendar_id)
            || !(5..=1024).contains(&id.len())
            || !id
                .bytes()
                .all(|byte| matches!(byte, b'0'..=b'9' | b'a'..=b'v'))
            || input.summary.trim().is_empty()
            || !valid_event_times(&input.start, &input.end)
            || !valid_attendees(&input.attendees)
            || !valid_send_updates(&input.send_updates)
        {
            return defect(CREATE);
        }
        let mut session = match self.0.session(call) {
            Ok(session) => session,
            Err(response) => return failed(CREATE, call, "", response),
        };
        let path = event_path(&input.calendar_id, id);
        let read = session
            .request(call, "GET", &path, None, "")
            .with_availability_for_transport();
        if !is_missing(&read) {
            return existing_event(call, input, id, read);
        }

        let target = write_path(
            format!("{}/events", calendar_path(&input.calendar_id)),
            &input.send_updates,
            input.request_conference,
        );
        let body = create_payload(input, id).to_string();
        let insert = session.request(call, "POST", &target, Some(body.as_bytes()), "");
        if insert.status == 409 && insert.branch != "invalidResponse" {
            let read = session
                .request(call, "GET", &path, None, "")
                .with_availability_for_transport();
            return existing_event(call, input, id, read);
        }
        if insert.failure.is_some() {
            return failed(CREATE, call, id, insert);
        }
        let Some(event) =
            responses::event(&insert.body, &input.calendar_id).filter(|event| event.id == id)
        else {
            return malformed(CREATE);
        };
        MutationAttempt::branch(
            "created",
            CreateEventOutput {
                event,
                was_already_created: false,
            },
            insert.receipt(call, id),
            None,
        )
    }
}

/// Patch only requested fields, using the ETag from the read.
pub struct UpdateEventOperation(Arc<Client>);

impl Mutation for UpdateEventOperation {
    type Input = UpdateEventInput;
    type Output = UpdateEventOutput;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateEvent::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_update(input) {
            return defect(UPDATE);
        }
        let mut session = match self.0.session(call) {
            Ok(session) => session,
            Err(response) => return failed(UPDATE, call, "", response),
        };
        let id = &input.event_id;
        let path = event_path(&input.calendar_id, id);
        let read = session
            .request(call, "GET", &path, None, "")
            .with_availability_for_transport();
        if read.failure.is_some() {
            return update_failure(call, id, read);
        }
        let Some(current) = responses::event(&read.body, &input.calendar_id) else {
            return malformed(UPDATE);
        };
        if current.status == "cancelled" {
            return not_found(read.receipt(call, id));
        }
        if update_is_applied(&current, input) {
            return MutationAttempt::branch(
                "updated",
                UpdateEventOutput {
                    event: current,
                    was_already_applied: true,
                },
                read.receipt(call, id),
                None,
            );
        }
        if current.etag.is_empty() {
            return malformed(UPDATE);
        }
        let target = write_path(path, &input.send_updates, false);
        let body = update_payload(input).to_string();
        let patch = session.request(call, "PATCH", &target, Some(body.as_bytes()), &current.etag);
        if patch.status == 412 && patch.branch != "invalidResponse" {
            return MutationAttempt::retry(
                failure(
                    UPDATE,
                    FailureKind::Conflict,
                    "Event changed after it was read",
                ),
                0.0,
            );
        }
        if patch.failure.is_some() {
            return update_failure(call, id, patch);
        }
        let Some(event) = responses::event(&patch.body, &input.calendar_id) else {
            return malformed(UPDATE);
        };
        MutationAttempt::branch(
            "updated",
            UpdateEventOutput {
                event,
                was_already_applied: false,
            },
            patch.receipt(call, id),
            None,
        )
    }
}

/// Build a create-event Step bound to a Google Calendar connection.
pub fn new_create_event_step<I>(
    config: MutationStepConfig<I, CreateEventOperation>,
) -> Result<MutationStep<I, CreateEventOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

/// Build an update-event Step bound to a Google Calendar connection.
pub fn new_update_event_step<I>(
    config: MutationStepConfig<I, UpdateEventOperation>,
) -> Result<MutationStep<I, UpdateEventOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

fn existing_event(
    call: &Call<'_>,
    input: &CreateEventInput,
    id: &str,
    read: Response,
) -> MutationAttempt<CreateEventOutput> {
    let receipt = read.receipt(call, id);
    if is_missing(&read) {
        if call.attempt().is_some_and(|attempt| attempt > 1) {
            return MutationAttempt::retry(
                failure(
                    CREATE,
                    FailureKind::Availability,
                    "The stable event ID is taken but the event is not yet readable",
                ),
                0.0,
            );
        }
        return MutationAttempt::branch(
            "conflict",
            CreateEventOutput::default(),
            receipt,
            Some(failure(
                CREATE,
                FailureKind::Conflict,
                "The stable event ID belongs to an unreadable event",
            )),
        );
    }
    if read.failure.is_some() {
        return failed(CREATE, call, id, read);
    }
    let Some(event) = responses::event(&read.body, &input.calendar_id) else {
        return malformed(CREATE);
    };
    if event.status == "cancelled" {
        return MutationAttempt::branch(
            "conflict",
            CreateEventOutput {
                event,
                was_already_created: false,
            },
            receipt,
            Some(failure(
                CREATE,
                FailureKind::Conflict,
                "The stable event ID belongs to a cancelled event",
            )),
        );
    }
    MutationAttempt::branch(
        "created",
        CreateEventOutput {
            event,
            was_already_created: true,
        },
        receipt,
        None,
    )
}

fn update_failure(
    call: &Call<'_>,
    id: &str,
    response: Response,
) -> MutationAttempt<UpdateEventOutput> {
    if is_missing(&response) {
        return not_found(response.receipt(call, id));
    }
    failed(UPDATE, call, id, response)
}

fn not_found(receipt: Receipt) -> MutationAttempt<UpdateEventOutput> {
    MutationAttempt::branch(
        "notFound",
        UpdateEventOutput::default(),
        receipt,
        Some(failure(
            UPDATE,
            FailureKind::NotFound,
            "Google Calendar event was not found",
        )),
    )
}

fn is_missing(response: &Response) -> bool {
    response.branch != "invalidResponse" && matches!(response.status, 404 | 410)
}

fn failed<O: Default>(
    operation: &str,
    call: &Call<'_>,
    id: &str,
    response: Response,
) -> MutationAttempt<O> {
    let problem = failure(
        operation,
        response.failure.expect("failed Google Calendar response"),
        "Google Calendar request could not be completed",
    );
    if matches!(response.branch, "" | "invalidResponse") {
        return MutationAttempt::retry(problem, response.retry_after);
    }
    MutationAttempt::branch(
        response.branch,
        O::default(),
        response.receipt(call, id),
        Some(problem),
    )
}

fn malformed<O>(operation: &str) -> MutationAttempt<O> {
    MutationAttempt::retry(
        failure(
            operation,
            FailureKind::Protocol,
            "Google Calendar returned invalid event data",
        ),
        0.0,
    )
}

fn defect<O: Default>(operation: &str) -> MutationAttempt<O> {
    MutationAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(failure(
            operation,
            FailureKind::Validation,
            "Invalid Google Calendar event input",
        )),
    )
}

fn valid_update(input: &UpdateEventInput) -> bool {
    valid_identifier(&input.calendar_id)
        && valid_identifier(&input.event_id)
        && valid_send_updates(&input.send_updates)
        && input
            .summary
            .as_ref()
            .is_none_or(|summary| !summary.trim().is_empty())
        && input.attendees.as_deref().is_none_or(valid_attendees)
        && match (&input.start, &input.end) {
            (Some(start), Some(end)) => valid_event_times(start, end),
            (None, None) => {
                input.summary.is_some() || input.description.is_some() || input.attendees.is_some()
            }
            _ => false,
        }
}

fn valid_event_times(start: &EventDateTime, end: &EventDateTime) -> bool {
    if !responses::valid_boundary(start) || !responses::valid_boundary(end) {
        return false;
    }
    match (start.date.is_empty(), end.date.is_empty()) {
        (false, false) => {
            start.time_zone.is_empty() && end.time_zone.is_empty() && start.date < end.date
        }
        (true, true) => {
            [start, end].into_iter().all(|boundary| {
                !boundary.time_zone.is_empty()
                    && responses::valid_optional_zone(&boundary.time_zone)
            }) && responses::parse_instant(&start.date_time)
                < responses::parse_instant(&end.date_time)
        }
        _ => false,
    }
}

fn valid_attendees(attendees: &[EventAttendeeInput]) -> bool {
    let mut seen = HashSet::new();
    attendees.iter().all(|attendee| {
        let email = &attendee.email;
        email.rsplit_once('@').is_some_and(|(local, domain)| {
            !local.is_empty() && !domain.is_empty() && !domain.chars().any(char::is_whitespace)
        }) && mailparse::addrparse(email).is_ok_and(|addresses| {
            matches!(
                addresses.as_slice(), [mailparse::MailAddr::Single(address)]
                    if address.display_name.is_none() && address.addr == *email
            )
        }) && seen.insert(email.to_lowercase())
    })
}

fn valid_send_updates(value: &str) -> bool {
    matches!(value, "" | "none" | "all" | "externalOnly")
}

fn write_path(path: String, send_updates: &str, conference: bool) -> String {
    let mut query = form_urlencoded::Serializer::new(String::new());
    if conference {
        query.append_pair("conferenceDataVersion", "1");
    }
    if !send_updates.is_empty() {
        query.append_pair("sendUpdates", send_updates);
    }
    let query = query.finish();
    if query.is_empty() {
        path
    } else {
        format!("{path}?{query}")
    }
}

fn create_payload(input: &CreateEventInput, id: &str) -> Value {
    let mut payload =
        json!({"id": id, "summary": input.summary, "start": input.start, "end": input.end});
    if !input.description.is_empty() {
        payload["description"] = json!(input.description);
    }
    if !input.attendees.is_empty() {
        payload["attendees"] = encode_attendees(&input.attendees);
    }
    if input.request_conference {
        payload["conferenceData"] = json!({"createRequest": {
            "requestId": id, "conferenceSolutionKey": {"type": "hangoutsMeet"}
        }});
    }
    payload
}

fn update_payload(input: &UpdateEventInput) -> Value {
    let mut fields = Map::new();
    for (name, value) in [
        ("summary", &input.summary),
        ("description", &input.description),
    ] {
        if let Some(value) = value {
            fields.insert(name.into(), json!(value));
        }
    }
    if let Some((start, end)) = input.start.as_ref().zip(input.end.as_ref()) {
        fields.insert("start".into(), encode_patch_boundary(start));
        fields.insert("end".into(), encode_patch_boundary(end));
    }
    if let Some(attendees) = &input.attendees {
        fields.insert("attendees".into(), encode_attendees(attendees));
    }
    Value::Object(fields)
}

fn encode_patch_boundary(boundary: &EventDateTime) -> Value {
    if boundary.date.is_empty() {
        json!({"date": null, "dateTime": boundary.date_time, "timeZone": boundary.time_zone})
    } else {
        json!({"date": boundary.date, "dateTime": null, "timeZone": null})
    }
}

fn encode_attendees(attendees: &[EventAttendeeInput]) -> Value {
    Value::Array(
        attendees
            .iter()
            .map(|attendee| {
                if attendee.is_optional {
                    json!({"email": attendee.email, "optional": true})
                } else {
                    json!({"email": attendee.email})
                }
            })
            .collect(),
    )
}

fn update_is_applied(event: &Event, input: &UpdateEventInput) -> bool {
    input
        .summary
        .as_ref()
        .is_none_or(|summary| *summary == event.summary)
        && input
            .description
            .as_ref()
            .is_none_or(|description| *description == event.description)
        && input
            .start
            .as_ref()
            .zip(input.end.as_ref())
            .is_none_or(|(start, end)| {
                same_boundary(&event.start, start) && same_boundary(&event.end, end)
            })
        && input.attendees.as_ref().is_none_or(|guests| {
            guests.len() == event.attendees.len()
                && event.attendees.iter().all(|attendee| {
                    guests.iter().any(|guest| {
                        guest.email.to_lowercase() == attendee.email.to_lowercase()
                            && guest.is_optional == attendee.is_optional
                    })
                })
        })
}

fn same_boundary(current: &EventDateTime, requested: &EventDateTime) -> bool {
    if !current.date.is_empty() || !requested.date.is_empty() {
        current.date == requested.date
    } else {
        current.time_zone == requested.time_zone
            && responses::parse_instant(&current.date_time)
                == responses::parse_instant(&requested.date_time)
    }
}
