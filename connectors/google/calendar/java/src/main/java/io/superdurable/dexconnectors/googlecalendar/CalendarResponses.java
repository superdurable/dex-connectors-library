// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.JsonNode;
import java.time.Instant;
import java.util.*;
import java.util.function.Function;

final class CalendarResponses {
  static final EventDateTime EMPTY_BOUNDARY = new EventDateTime("", "", "");
  static final Event EMPTY_EVENT = new Event("", "", "", "", "", "", EMPTY_BOUNDARY,
      EMPTY_BOUNDARY, false, "", "", null, "", "", null, null, "", "", "", "", "");
  static final ListEventsOutput EMPTY_PAGE = new ListEventsOutput("", "", "", "", null, "");
  static final QueryFreeBusyOutput EMPTY_AVAILABILITY = new QueryFreeBusyOutput("", "", "", null);

  private CalendarResponses() {}

  static Event event(JsonNode resource, String calendarId) {
    requireObject(resource);
    String id = text(resource, "id");
    if (id.isEmpty()) throw malformed();
    String status = text(resource, "status");
    JsonNode startNode = resource.path("start");
    JsonNode endNode = resource.path("end");
    EventDateTime start = boundary(startNode);
    EventDateTime end = boundary(endNode);
    boolean allDay = !start.date.isEmpty();
    if (!"cancelled".equals(status) || present(startNode) || present(endNode)) {
      if (!CalendarValues.isBoundary(start) || !CalendarValues.isBoundary(end)
          || allDay != !end.date.isEmpty()) throw malformed();
    }
    JsonNode original = resource.path("originalStartTime");
    JsonNode organizer = objectIfPresent(resource.path("organizer"));
    return new Event(
        id, calendarId, status, text(resource, "summary"), text(resource, "description"),
        text(resource, "location"), start, end, allDay,
        CalendarValues.firstNonempty(text(resource, "transparency"), "opaque"),
        text(resource, "visibility"), array(resource, "attendees", CalendarResponses::attendee),
        text(organizer, "email"), text(resource, "recurringEventId"),
        present(original) ? boundary(original) : null,
        conference(resource.path("conferenceData")), text(resource, "htmlLink"),
        text(resource, "iCalUID"), text(resource, "etag"), text(resource, "created"),
        text(resource, "updated"));
  }

  static ListEventsOutput eventPage(JsonNode page, ListEventsInput input) {
    requireObject(page);
    String zone = text(page, "timeZone");
    if (!CalendarValues.isZone(zone)) throw malformed();
    List<Event> events = array(page, "items", item -> event(item, input.calendarId));
    events.removeIf(event -> "cancelled".equals(event.status));
    return new ListEventsOutput(input.calendarId, input.timeMin, input.timeMax, zone,
        events, text(page, "nextPageToken"));
  }

  static QueryFreeBusyOutput availability(JsonNode response, QueryFreeBusyInput input) {
    requireObject(response);
    JsonNode calendars = response.path("calendars");
    requireObject(calendars);
    List<CalendarFreeBusy> availability = new ArrayList<>();
    for (String id : input.calendarIds) {
      JsonNode calendar = findCalendar(calendars, id);
      // Google null decodes as an empty availability entry in the Go contract.
      if (!calendar.isNull()) requireObject(calendar);
      availability.add(new CalendarFreeBusy(id,
          array(calendar, "busy", CalendarResponses::interval),
          array(calendar, "errors", CalendarResponses::freeBusyError)));
    }
    return new QueryFreeBusyOutput(
        CalendarValues.firstNonempty(text(response, "timeMin"), input.timeMin),
        CalendarValues.firstNonempty(text(response, "timeMax"), input.timeMax),
        CalendarValues.firstNonempty(input.timeZone, "UTC"), availability);
  }

  private static JsonNode findCalendar(JsonNode calendars, String id) {
    JsonNode exact = calendars.get(id);
    if (exact != null) return exact;
    Iterator<Map.Entry<String, JsonNode>> entries = calendars.fields();
    while (entries.hasNext()) {
      Map.Entry<String, JsonNode> entry = entries.next();
      if (entry.getKey().equalsIgnoreCase(id)) return entry.getValue();
    }
    throw malformed();
  }

  private static BusyInterval interval(JsonNode item) {
    requireObject(item);
    String start = text(item, "start"), end = text(item, "end");
    Instant lower = CalendarValues.instant(start), upper = CalendarValues.instant(end);
    if (lower == null || upper == null || !upper.isAfter(lower)) throw malformed();
    return new BusyInterval(start, end);
  }

  private static FreeBusyError freeBusyError(JsonNode item) {
    objectIfPresent(item);
    return new FreeBusyError(text(item, "domain"), text(item, "reason"));
  }

  private static EventDateTime boundary(JsonNode value) {
    objectIfPresent(value);
    return new EventDateTime(text(value, "date"), text(value, "dateTime"), text(value, "timeZone"));
  }

  private static EventAttendee attendee(JsonNode value) {
    objectIfPresent(value);
    return new EventAttendee(text(value, "email"), text(value, "displayName"),
        text(value, "responseStatus"), flag(value, "optional"), flag(value, "organizer"),
        flag(value, "self"), flag(value, "resource"));
  }

  private static EventConference conference(JsonNode value) {
    if (!present(value)) return null;
    requireObject(value);
    JsonNode solution = objectIfPresent(value.path("conferenceSolution"));
    JsonNode key = objectIfPresent(solution.path("key"));
    JsonNode request = objectIfPresent(value.path("createRequest"));
    JsonNode status = objectIfPresent(request.path("status"));
    List<JsonNode> points = array(value, "entryPoints", CalendarResponses::objectIfPresent);
    String video = "";
    boolean foundVideo = false;
    for (JsonNode point : points) {
      String type = text(point, "entryPointType"), uri = text(point, "uri");
      if (!foundVideo && "video".equals(type)) {
        video = uri;
        foundVideo = true;
      }
    }
    return new EventConference(text(key, "type"), text(value, "conferenceId"), video,
        text(status, "statusCode"));
  }

  private static boolean present(JsonNode value) {
    return !value.isMissingNode() && !value.isNull();
  }

  private static void requireObject(JsonNode value) {
    if (value == null || !value.isObject()) throw malformed();
  }

  private static JsonNode objectIfPresent(JsonNode value) {
    if (present(value)) requireObject(value);
    return value;
  }

  private static String text(JsonNode value, String key) {
    JsonNode field = value.path(key);
    if (!present(field)) return "";
    if (!field.isTextual()) throw malformed();
    return field.textValue();
  }

  private static boolean flag(JsonNode value, String key) {
    JsonNode field = value.path(key);
    if (!present(field)) return false;
    if (!field.isBoolean()) throw malformed();
    return field.booleanValue();
  }

  private static <T> List<T> array(JsonNode value, String key, Function<JsonNode, T> decode) {
    List<T> items = new ArrayList<>();
    JsonNode array = value.path(key);
    if (!present(array)) return items;
    if (!array.isArray()) throw malformed();
    for (JsonNode item : array) items.add(decode.apply(item));
    return items;
  }

  private static IllegalArgumentException malformed() {
    return new IllegalArgumentException("Google Calendar returned malformed data");
  }
}
