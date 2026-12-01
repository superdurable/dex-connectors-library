// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    BusyInterval, CalendarFreeBusy, Event, EventAttendee, EventConference, EventDateTime,
    FreeBusyError, ListEventsInput, ListEventsOutput, QueryFreeBusyInput, QueryFreeBusyOutput,
};
use chrono::{DateTime, FixedOffset, NaiveDate, TimeDelta};
use serde::Deserialize;
use std::collections::BTreeMap;

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(crate) struct WireEvent {
    id: Option<String>,
    status: Option<String>,
    summary: Option<String>,
    description: Option<String>,
    location: Option<String>,
    start: Option<EventDateTime>,
    end: Option<EventDateTime>,
    transparency: Option<String>,
    visibility: Option<String>,
    attendees: Option<Vec<WireAttendee>>,
    organizer: Option<WirePerson>,
    recurring_event_id: Option<String>,
    original_start_time: Option<EventDateTime>,
    conference_data: Option<WireConference>,
    html_link: Option<String>,
    #[serde(rename = "iCalUID")]
    i_cal_uid: Option<String>,
    etag: Option<String>,
    created: Option<String>,
    updated: Option<String>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct WireAttendee {
    email: Option<String>,
    display_name: Option<String>,
    response_status: Option<String>,
    optional: Option<bool>,
    organizer: Option<bool>,
    #[serde(rename = "self")]
    is_self: Option<bool>,
    resource: Option<bool>,
}

#[derive(Deserialize)]
struct WirePerson {
    email: Option<String>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct WireConference {
    conference_id: Option<String>,
    conference_solution: Option<ConferenceSolution>,
    create_request: Option<ConferenceRequest>,
    entry_points: Option<Vec<EntryPoint>>,
}

#[derive(Deserialize)]
struct ConferenceSolution {
    key: Option<ConferenceKey>,
}

#[derive(Deserialize)]
struct ConferenceKey {
    #[serde(rename = "type")]
    solution_type: Option<String>,
}

#[derive(Deserialize)]
struct ConferenceRequest {
    status: Option<ConferenceStatus>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct ConferenceStatus {
    status_code: Option<String>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct EntryPoint {
    entry_point_type: Option<String>,
    uri: Option<String>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct EventPage {
    time_zone: Option<String>,
    next_page_token: Option<String>,
    items: Option<Vec<WireEvent>>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct FreeBusyPage {
    time_min: Option<String>,
    time_max: Option<String>,
    calendars: BTreeMap<String, Option<WireAvailability>>,
}

#[derive(Default, Deserialize)]
struct WireAvailability {
    busy: Option<Vec<BusyInterval>>,
    errors: Option<Vec<FreeBusyError>>,
}

pub(crate) fn event(body: &[u8], calendar_id: &str) -> Option<Event> {
    convert_event(serde_json::from_slice(body).ok()?, calendar_id)
}

pub(crate) fn events(body: &[u8], input: &ListEventsInput) -> Option<ListEventsOutput> {
    let page: Option<EventPage> = serde_json::from_slice(body).ok()?;
    let page = page.unwrap_or_default();
    let time_zone = page.time_zone.unwrap_or_default();
    if !valid_optional_zone(&time_zone) {
        return None;
    }
    let mut events = Vec::new();
    for item in page.items.unwrap_or_default() {
        let event = convert_event(item, &input.calendar_id)?;
        if event.status != "cancelled" {
            events.push(event);
        }
    }
    Some(ListEventsOutput {
        calendar_id: input.calendar_id.clone(),
        time_min: input.time_min.clone(),
        time_max: input.time_max.clone(),
        time_zone,
        events,
        next_page_token: page.next_page_token.unwrap_or_default(),
    })
}

pub(crate) fn free_busy(body: &[u8], input: &QueryFreeBusyInput) -> Option<QueryFreeBusyOutput> {
    let page: FreeBusyPage = serde_json::from_slice(body).ok()?;
    let calendars = input
        .calendar_ids
        .iter()
        .map(|id| {
            let availability = page.calendars.get(id).or_else(|| {
                page.calendars
                    .iter()
                    .find(|(key, _)| key.eq_ignore_ascii_case(id))
                    .map(|(_, value)| value)
            })?;
            let busy = availability
                .as_ref()
                .and_then(|item| item.busy.as_deref())
                .unwrap_or_default();
            for interval in busy {
                if parse_instant(&interval.end)? <= parse_instant(&interval.start)? {
                    return None;
                }
            }
            Some(CalendarFreeBusy {
                calendar_id: id.clone(),
                busy: busy.to_vec(),
                errors: availability
                    .as_ref()
                    .and_then(|item| item.errors.clone())
                    .unwrap_or_default(),
            })
        })
        .collect::<Option<Vec<_>>>()?;
    Some(QueryFreeBusyOutput {
        time_min: fallback(page.time_min, &input.time_min),
        time_max: fallback(page.time_max, &input.time_max),
        time_zone: fallback(Some(input.time_zone.clone()), "UTC"),
        calendars,
    })
}

pub(crate) fn convert_event(wire: WireEvent, calendar_id: &str) -> Option<Event> {
    let id = wire.id.filter(|id| !id.is_empty())?;
    let status = wire.status.unwrap_or_default();
    let must_validate = status != "cancelled" || wire.start.is_some() || wire.end.is_some();
    let start = wire.start.unwrap_or_default();
    let end = wire.end.unwrap_or_default();
    let is_all_day = !start.date.is_empty();
    if must_validate
        && (!valid_boundary(&start) || !valid_boundary(&end) || is_all_day == end.date.is_empty())
    {
        return None;
    }
    Some(Event {
        id,
        calendar_id: calendar_id.into(),
        status,
        summary: wire.summary.unwrap_or_default(),
        description: wire.description.unwrap_or_default(),
        location: wire.location.unwrap_or_default(),
        start,
        end,
        is_all_day,
        transparency: fallback(wire.transparency, "opaque"),
        visibility: wire.visibility.unwrap_or_default(),
        attendees: wire
            .attendees
            .unwrap_or_default()
            .into_iter()
            .map(WireAttendee::into_attendee)
            .collect(),
        organizer_email: wire
            .organizer
            .and_then(|person| person.email)
            .unwrap_or_default(),
        recurring_event_id: wire.recurring_event_id.unwrap_or_default(),
        original_start_time: wire.original_start_time,
        conference: wire.conference_data.map(WireConference::into_conference),
        html_link: wire.html_link.unwrap_or_default(),
        i_cal_uid: wire.i_cal_uid.unwrap_or_default(),
        etag: wire.etag.unwrap_or_default(),
        created: wire.created.unwrap_or_default(),
        updated: wire.updated.unwrap_or_default(),
    })
}

impl WireAttendee {
    fn into_attendee(self) -> EventAttendee {
        EventAttendee {
            email: self.email.unwrap_or_default(),
            display_name: self.display_name.unwrap_or_default(),
            response_status: self.response_status.unwrap_or_default(),
            is_optional: self.optional.unwrap_or_default(),
            is_organizer: self.organizer.unwrap_or_default(),
            is_self: self.is_self.unwrap_or_default(),
            is_resource: self.resource.unwrap_or_default(),
        }
    }
}

impl WireConference {
    fn into_conference(self) -> EventConference {
        EventConference {
            conference_id: self.conference_id.unwrap_or_default(),
            solution_type: self
                .conference_solution
                .and_then(|solution| solution.key)
                .and_then(|key| key.solution_type)
                .unwrap_or_default(),
            create_request_status: self
                .create_request
                .and_then(|request| request.status)
                .and_then(|status| status.status_code)
                .unwrap_or_default(),
            join_url: self
                .entry_points
                .unwrap_or_default()
                .into_iter()
                .find(|entry| entry.entry_point_type.as_deref() == Some("video"))
                .and_then(|entry| entry.uri)
                .unwrap_or_default(),
        }
    }
}

fn fallback(value: Option<String>, default: &str) -> String {
    value
        .filter(|text| !text.is_empty())
        .unwrap_or_else(|| default.into())
}

pub(crate) fn valid_boundary(boundary: &EventDateTime) -> bool {
    match (boundary.date.is_empty(), boundary.date_time.is_empty()) {
        (false, true) => {
            boundary.date.len() == 10
                && NaiveDate::parse_from_str(&boundary.date, "%Y-%m-%d").is_ok()
        }
        (true, false) => parse_instant(&boundary.date_time).is_some(),
        _ => false,
    }
}

pub(crate) fn parse_instant(value: &str) -> Option<DateTime<FixedOffset>> {
    let bytes = value.as_bytes();
    if bytes.get(10) != Some(&b'T')
        || !matches!(bytes.get(17), Some(b'0'..=b'5'))
        || value.ends_with('z')
    {
        return None;
    }
    DateTime::parse_from_rfc3339(&value.replace(',', ".")).ok()
}

pub(crate) fn valid_window(minimum: &str, maximum: &str) -> bool {
    matches!((parse_instant(minimum), parse_instant(maximum)), (Some(start), Some(end))
        if end > start && end - start <= TimeDelta::days(366))
}

pub(crate) fn valid_optional_zone(zone: &str) -> bool {
    zone.is_empty() || (zone != "Local" && zone.parse::<chrono_tz::Tz>().is_ok())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn preserves_all_day_dates_and_maps_attendees_and_video_conferences() {
        let output = event(
            br#"{
            "id":"series_instance",
            "start":{"date":"2026-03-08","dateTime":null},
            "end":{"date":"2026-03-09"},
            "originalStartTime":{"date":"2026-03-08"},
            "iCalUID":"series@example.invalid",
            "attendees":[{"email":"guest@example.invalid","optional":true,"self":true}],
            "conferenceData":{
                "conferenceSolution":{"key":{"type":"hangoutsMeet"}},
                "createRequest":{"status":{"statusCode":"success"}},
                "entryPoints":[{"entryPointType":"phone","uri":"tel:123"},
                              {"entryPointType":"video","uri":"https://meet.google.com/example"}]
            }
        }"#,
            "primary",
        )
        .unwrap();
        assert!(output.is_all_day);
        assert_eq!(output.start.date, "2026-03-08");
        assert_eq!(output.transparency, "opaque");
        assert_eq!(output.i_cal_uid, "series@example.invalid");
        assert!(output.attendees[0].is_optional && output.attendees[0].is_self);
        assert_eq!(
            output.conference.unwrap().join_url,
            "https://meet.google.com/example"
        );
    }

    #[test]
    fn returns_bare_cancelled_events_by_id_and_omits_them_from_pages() {
        let cancelled = event(
            br#"{"id":"deleted_instance","status":"cancelled"}"#,
            "primary",
        )
        .unwrap();
        assert_eq!(cancelled.status, "cancelled");
        assert!(cancelled.start.date.is_empty() && cancelled.start.date_time.is_empty());
        let page = events(
            br#"{"timeZone":"America/Los_Angeles","nextPageToken":"opaque",
            "items":[{"id":"deleted_instance","status":"cancelled"}]}"#,
            &ListEventsInput {
                calendar_id: "primary".into(),
                ..ListEventsInput::default()
            },
        )
        .unwrap();
        assert!(page.events.is_empty());
        assert_eq!(page.next_page_token, "opaque");
        assert!(event(br#"{"id":"bad","start":{"date":"2026-03-08"},"end":{"dateTime":"2026-03-09T00:00:00Z"}}"#, "primary").is_none());
    }

    #[test]
    fn orders_availability_by_requested_id_and_compares_interval_instants() {
        let input = QueryFreeBusyInput {
            calendar_ids: vec![
                "Second@example.invalid".into(),
                "first@example.invalid".into(),
            ],
            ..QueryFreeBusyInput::default()
        };
        let page = free_busy(br#"{"calendars":{"first@example.invalid":{"errors":[{"domain":"global","reason":"notFound"}]},
            "second@example.invalid":{"busy":[{"start":"2026-03-08T10:00:00+03:00","end":"2026-03-08T08:00:00Z"}]}}}"#,
            &input).unwrap();
        assert_eq!(page.time_zone, "UTC");
        assert_eq!(page.calendars[0].calendar_id, "Second@example.invalid");
        assert_eq!(page.calendars[1].errors[0].reason, "notFound");
        assert!(!valid_window(
            "2024-01-01T00:00:00Z",
            "2025-01-01T00:00:00.000000001Z"
        ));
        assert!(valid_window("2024-01-01T00:00:00Z", "2025-01-01T00:00:00Z"));
    }
}
