// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Deserializer, Serialize};

/// One event boundary, represented by a date or an explicit-offset instant.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EventDateTime {
    /// An all-day YYYY-MM-DD date.
    #[serde(
        skip_serializing_if = "String::is_empty",
        deserialize_with = "null_as_empty"
    )]
    pub date: String,
    /// An RFC 3339 instant for a timed event.
    #[serde(
        skip_serializing_if = "String::is_empty",
        deserialize_with = "null_as_empty"
    )]
    pub date_time: String,
    /// IANA time zone, if supplied by Google.
    #[serde(
        skip_serializing_if = "String::is_empty",
        deserialize_with = "null_as_empty"
    )]
    pub time_zone: String,
}

fn null_as_empty<'de, D: Deserializer<'de>>(value: D) -> Result<String, D::Error> {
    Ok(Option::<String>::deserialize(value)?.unwrap_or_default())
}

/// One Google Calendar event or expanded recurring instance.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Event {
    /// Provider event ID.
    pub id: String,
    /// Calendar from which this event was read.
    pub calendar_id: String,
    /// Provider event status.
    pub status: String,
    /// Event title.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub summary: String,
    /// Event description, which may contain HTML.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Event location.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub location: String,
    /// Inclusive start boundary.
    pub start: EventDateTime,
    /// Exclusive end boundary.
    pub end: EventDateTime,
    /// Whether the event uses dates instead of instants.
    pub is_all_day: bool,
    /// Whether the event blocks time.
    pub transparency: String,
    /// Provider visibility.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub visibility: String,
    /// Google guests in provider order.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub attendees: Vec<EventAttendee>,
    /// Event organizer's email address.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub organizer_email: String,
    /// Parent event ID for an expanded instance.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub recurring_event_id: String,
    /// Original start of the recurring instance.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub original_start_time: Option<EventDateTime>,
    /// Conference information, when attached.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub conference: Option<EventConference>,
    /// Google Calendar link.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub html_link: String,
    /// RFC 5545 identifier shared by recurring instances.
    #[serde(rename = "iCalUID", skip_serializing_if = "String::is_empty")]
    pub i_cal_uid: String,
    /// Provider event version for conditional updates.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub etag: String,
    /// Provider creation time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub created: String,
    /// Provider last-modified time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub updated: String,
}

/// One guest of a Google Calendar event.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EventAttendee {
    /// Guest email address.
    pub email: String,
    /// Guest display name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub display_name: String,
    /// Provider response state.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub response_status: String,
    /// Whether the guest is optional.
    pub is_optional: bool,
    /// Whether this is the organizer.
    pub is_organizer: bool,
    /// Whether this is the calendar owner being read.
    pub is_self: bool,
    /// Whether this is a room or other resource.
    pub is_resource: bool,
}

/// Conference details for an event.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EventConference {
    /// Google conference solution key.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub solution_type: String,
    /// Provider conference ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub conference_id: String,
    /// Video conference entry URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub join_url: String,
    /// The provider's conference creation status.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub create_request_status: String,
}

/// List one page of events overlapping a bounded window.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListEventsInput {
    /// Calendar ID or primary.
    pub calendar_id: String,
    /// Window start as explicit-offset RFC 3339.
    pub time_min: String,
    /// Window end as explicit-offset RFC 3339. The window is at most 366 days.
    pub time_max: String,
    /// Optional provider text search.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub query: String,
    /// Page size from one to 250. Zero selects 50.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Continuation from a prior page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_token: String,
    /// Optional IANA zone for returned offsets.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub time_zone: String,
}

/// One page of events and the window Google checked.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListEventsOutput {
    /// Calendar that was listed.
    pub calendar_id: String,
    /// Requested window start.
    pub time_min: String,
    /// Requested window end.
    pub time_max: String,
    /// Calendar IANA time zone from the provider.
    pub time_zone: String,
    /// Page of events in start order. Cancelled entries are omitted.
    pub events: Vec<Event>,
    /// Continuation, or empty on the last page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_page_token: String,
}

/// Identify an event to read.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetEventInput {
    /// Calendar ID or primary.
    pub calendar_id: String,
    /// Event ID, including an expanded recurring instance ID.
    pub event_id: String,
    /// Optional IANA zone for returned offsets.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub time_zone: String,
}

/// Check availability for one to 50 calendars in a bounded window.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryFreeBusyInput {
    /// Unique ID values from the calendar picker, or primary.
    pub calendar_ids: Vec<String>,
    /// Window start as explicit-offset RFC 3339.
    pub time_min: String,
    /// Window end as explicit-offset RFC 3339. The window is at most 366 days.
    pub time_max: String,
    /// IANA zone for returned offsets. Blank selects UTC.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub time_zone: String,
}

/// Busy intervals and any per-calendar errors.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryFreeBusyOutput {
    /// Checked start time.
    pub time_min: String,
    /// Checked end time.
    pub time_max: String,
    /// Zone of returned offsets.
    pub time_zone: String,
    /// Availability in requested calendar order.
    pub calendars: Vec<CalendarFreeBusy>,
}

/// Availability of one calendar.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CalendarFreeBusy {
    /// Requested calendar ID.
    pub calendar_id: String,
    /// Busy ranges in provider order.
    pub busy: Vec<BusyInterval>,
    /// Errors reported by Google for this calendar.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub errors: Vec<FreeBusyError>,
}

/// One busy range.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BusyInterval {
    /// Inclusive start as explicit-offset RFC 3339.
    pub start: String,
    /// Exclusive end as explicit-offset RFC 3339.
    pub end: String,
}

/// One Google error for a free/busy lookup.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FreeBusyError {
    /// Google's broad error domain.
    pub domain: String,
    /// Google's provider reason.
    pub reason: String,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// A guest invited to a Calendar event.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EventAttendeeInput {
    /// One bare email address without a display name.
    pub email: String,
    /// Whether attendance is optional.
    pub is_optional: bool,
}

/// Create a timed or all-day event under a stable Google event ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateEventInput {
    /// A writable calendar selected in Connections, or `primary`.
    pub calendar_id: String,
    /// Lowercase base32hex event ID. Blank derives it from the Call ID.
    pub event_id: String,
    /// Required event title.
    pub summary: String,
    /// Optional event description.
    pub description: String,
    /// Inclusive start boundary.
    pub start: EventDateTime,
    /// Exclusive end boundary, using the same date or time form as start.
    pub end: EventDateTime,
    /// Guest addresses and optional attendance flags.
    pub attendees: Vec<EventAttendeeInput>,
    /// Ask Google to attach a Google Meet conference.
    pub request_conference: bool,
    /// Guest notification mode. Blank sends no updates.
    pub send_updates: String,
}

/// Result of inserting or locating an event by its stable ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct CreateEventOutput {
    /// Event returned by Google.
    pub event: Event,
    /// Whether the event already existed when read.
    pub was_already_created: bool,
}

/// Replace selected fields of an existing Calendar event.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateEventInput {
    /// Calendar holding the event, or `primary`.
    pub calendar_id: String,
    /// Event ID, including those of expanded recurring instances.
    pub event_id: String,
    /// Replace the title with a nonblank value when supplied.
    pub summary: Option<String>,
    /// Replace the description when supplied. Empty clears it.
    pub description: Option<String>,
    /// Inclusive start boundary. Set together with end.
    pub start: Option<EventDateTime>,
    /// Exclusive end boundary. Set together with start.
    pub end: Option<EventDateTime>,
    /// Replace every guest. An empty list removes all guests.
    pub attendees: Option<Vec<EventAttendeeInput>>,
    /// Guest notification mode. Blank sends no updates.
    pub send_updates: String,
}

/// Result of applying or confirming a Calendar event patch.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct UpdateEventOutput {
    /// Event holding the requested fields.
    pub event: Event,
    /// Whether the read found all requested values and skipped the patch.
    pub was_already_applied: bool,
}
