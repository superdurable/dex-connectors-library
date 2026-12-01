// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.regex.Pattern;

final class CalendarMutations {
  private static final Pattern EVENT_ID = Pattern.compile("[0-9a-v]{5,1024}");
  private static final String ATOM = "[a-zA-Z0-9!#$%&'*+/=?^_`{|}~\\-\\p{L}\\p{M}\\p{N}]+";
  private static final Pattern ADDRESS = Pattern.compile(ATOM + "(?:\\." + ATOM + ")*@" + ATOM + "(?:\\." + ATOM + ")*");

  private CalendarMutations() {}

  static final class CreateEvent extends EventMutation<CreateEventInput, CreateEventOutput> {
    CreateEvent(CalendarClient client) {
      super(client, "createEvent", new CreateEventOutput(CalendarResponses.EMPTY_EVENT, false));
    }

    @Override
    public String idempotencyKey(CallId callId, CreateEventInput input) {
      return input != null && !input.eventId.isEmpty() ? input.eventId : callId.value().replace("-", "");
    }

    @Override
    boolean isValid(Call call, CreateEventInput input) {
      return CalendarValues.isIdentifier(input.calendarId) && EVENT_ID.matcher(call.getIdempotencyKey()).matches()
          && !isBlank(input.summary) && validTimes(input.start, input.end)
          && validGuests(input.attendees) && validNotifications(input.sendUpdates);
    }

    @Override
    MutationAttempt<CreateEventOutput> execute(CalendarClient.Session session, Call call, CreateEventInput input)
        throws InterruptedException {
      String id = call.getIdempotencyKey();
      String path = CalendarClient.eventPath(input.calendarId, id);
      CalendarExchange current = read(session, path);
      if (!current.missing()) return resolveExisting(session, call, current, input.calendarId, id);
      String target = requestTarget(CalendarClient.calendarPath(input.calendarId) + "/events",
          input.sendUpdates, input.requestConference);
      ObjectNode payload = CalendarClient.JSON.createObjectNode().put("id", id).put("summary", input.summary);
      payload.set("start", CalendarClient.JSON.valueToTree(input.start));
      payload.set("end", CalendarClient.JSON.valueToTree(input.end));
      if (!input.description.isEmpty()) payload.put("description", input.description);
      if (!input.attendees.isEmpty()) payload.set("attendees", encodeGuests(input.attendees));
      if (input.requestConference)
        payload.putObject("conferenceData").putObject("createRequest").put("requestId", id)
            .putObject("conferenceSolutionKey").put("type", "hangoutsMeet");
      CalendarExchange inserted = write(session, "POST", target, payload, "");
      if (inserted.problem == null && inserted.status == 409)
        return resolveExisting(session, call, read(session, path), input.calendarId, id);
      if (!inserted.succeeded()) return failed(session, inserted, id, false);
      Event event = CalendarResponses.event(inserted.document, input.calendarId);
      if (!id.equals(event.id)) return retry(FailureKind.PROTOCOL, "Google returned another event ID", Duration.ZERO);
      return MutationAttempt.branch("created", new CreateEventOutput(event, false), session.receipt(inserted, id));
    }

    private MutationAttempt<CreateEventOutput> resolveExisting(CalendarClient.Session session, Call call,
        CalendarExchange current, String calendar, String id) {
      Receipt receipt = session.receipt(current, id);
      if (current.missing()) {
        if (call.getContext() != null && call.getContext().getAttempt() > 1)
          return retry(FailureKind.AVAILABILITY, "The stable event ID is taken but not readable yet", Duration.ZERO);
        return reject("conflict", empty, FailureKind.CONFLICT, "The stable event ID belongs to an unreadable event", receipt);
      }
      if (!current.succeeded()) return failed(session, current, id, false);
      Event event = CalendarResponses.event(current.document, calendar);
      if ("cancelled".equals(event.status))
        return reject("conflict", new CreateEventOutput(event, false), FailureKind.CONFLICT,
            "The stable event ID belongs to a cancelled event", receipt);
      return MutationAttempt.branch("created", new CreateEventOutput(event, true), receipt);
    }
  }

  static final class UpdateEvent extends EventMutation<UpdateEventInput, UpdateEventOutput> {
    UpdateEvent(CalendarClient client) {
      super(client, "updateEvent", new UpdateEventOutput(CalendarResponses.EMPTY_EVENT, false));
    }

    @Override
    boolean isValid(Call call, UpdateEventInput input) {
      return CalendarValues.isIdentifier(input.calendarId) && CalendarValues.isIdentifier(input.eventId)
          && validNotifications(input.sendUpdates)
          && (input.summary == null || !isBlank(input.summary))
          && (input.attendees == null || validGuests(input.attendees))
          && (input.start != null || input.end != null
              ? validTimes(input.start, input.end)
              : input.summary != null || input.description != null || input.attendees != null);
    }

    @Override
    MutationAttempt<UpdateEventOutput> execute(CalendarClient.Session session, Call call, UpdateEventInput input)
        throws InterruptedException {
      String id = input.eventId;
      String path = CalendarClient.eventPath(input.calendarId, id);
      CalendarExchange current = read(session, path);
      if (!current.succeeded()) return failed(session, current, id, true);
      Event event = CalendarResponses.event(current.document, input.calendarId);
      Receipt receipt = session.receipt(current, id);
      if ("cancelled".equals(event.status))
        return reject("notFound", empty, FailureKind.NOT_FOUND, "The event was cancelled", receipt);
      if (isApplied(event, input))
        return MutationAttempt.branch("updated", new UpdateEventOutput(event, true), receipt);
      if (event.etag.isEmpty()) return retry(FailureKind.PROTOCOL, "Google did not return an event ETag", Duration.ZERO);

      ObjectNode payload = CalendarClient.JSON.createObjectNode();
      if (input.summary != null) payload.put("summary", input.summary);
      if (input.description != null) payload.put("description", input.description);
      if (input.start != null) {
        payload.set("start", patchBoundary(input.start));
        payload.set("end", patchBoundary(input.end));
      }
      if (input.attendees != null) payload.set("attendees", encodeGuests(input.attendees));
      CalendarExchange patch = write(session, "PATCH", requestTarget(path, input.sendUpdates, false), payload, event.etag);
      if (patch.problem == null && patch.status == 412)
        return retry(FailureKind.CONFLICT, "The event changed after it was read", Duration.ZERO);
      if (!patch.succeeded()) return failed(session, patch, id, true);
      Event updated = CalendarResponses.event(patch.document, input.calendarId);
      return MutationAttempt.branch("updated", new UpdateEventOutput(updated, false), session.receipt(patch, id));
    }
  }

  private abstract static class EventMutation<I, O> implements Mutation<I, O> {
    private final CalendarClient client;
    private final String name;
    private final MutationDefinition definition;
    final O empty;

    EventMutation(CalendarClient client, String name, O empty) {
      this.client = client;
      this.name = name;
      this.empty = empty;
      this.definition = CalendarClient.definition(name, MutationDefinition.class);
      this.definition.validate();
    }

    @Override
    public MutationDefinition definition() {
      return definition;
    }

    @Override
    public String idempotencyKey(CallId callId, I input) {
      return callId.value();
    }

    @Override
    public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
      if (input == null || !isValid(call, input))
        return reject("defect", empty, FailureKind.VALIDATION, "Invalid Google Calendar event input", Receipt.empty());
      CalendarClient.Session session;
      try {
        session = client.open(call);
      } catch (IOException | RuntimeException unavailable) {
        return retry(FailureKind.AUTHENTICATION, "Google Calendar credentials temporarily unavailable", Duration.ZERO);
      }
      if (session == null)
        return reject("defect", empty, FailureKind.AUTHENTICATION, "Google Calendar credentials are unavailable", Receipt.empty());
      try {
        return execute(session, call, input);
      } catch (IllegalArgumentException malformed) {
        return retry(FailureKind.PROTOCOL, "Google Calendar returned invalid event data", Duration.ZERO);
      }
    }

    abstract boolean isValid(Call call, I input);

    abstract MutationAttempt<O> execute(CalendarClient.Session session, Call call, I input) throws InterruptedException;

    MutationAttempt<O> failed(CalendarClient.Session session, CalendarExchange exchange, String id, boolean recognizesMissing) {
      if (recognizesMissing && exchange.missing())
        return reject("notFound", empty, FailureKind.NOT_FOUND, "Google Calendar event was not found", session.receipt(exchange, id));
      if (exchange.problem == FailureKind.LOCAL_DEFECT)
        return reject("defect", empty, exchange.problem, "Invalid Google Calendar event request", Receipt.empty());
      if (exchange.problem != null || exchange.retryable())
        return retry(exchange.kind(), "Google Calendar event request could not complete", exchange.retryDelay());
      return reject("providerRejected", empty, exchange.kind(), "Google Calendar rejected the request", session.receipt(exchange, id));
    }

    MutationAttempt<O> reject(String branch, O output, FailureKind kind, String detail, Receipt receipt) {
      return MutationAttempt.branch(branch, output, receipt, CalendarClient.failure(name, kind, detail));
    }

    MutationAttempt<O> retry(FailureKind kind, String detail, Duration delay) {
      return MutationAttempt.retry(CalendarClient.failure(name, kind, detail), delay == null ? Duration.ZERO : delay);
    }
  }

  private static CalendarExchange read(CalendarClient.Session session, String path) throws InterruptedException {
    return exchange(session, "GET", path, null, "", FailureKind.AVAILABILITY);
  }

  private static CalendarExchange write(CalendarClient.Session session, String method, String path,
      ObjectNode payload, String etag) throws InterruptedException {
    return exchange(session, method, path, payload.toString().getBytes(StandardCharsets.UTF_8), etag, FailureKind.TRANSPORT);
  }

  private static CalendarExchange exchange(CalendarClient.Session session, String method, String path, byte[] payload,
      String etag, FailureKind transportFailure) throws InterruptedException {
    try {
      return session.send(method, path, payload, etag);
    } catch (IOException unavailable) {
      return new CalendarExchange(0, null, "", "", transportFailure);
    } catch (IllegalArgumentException invalid) {
      return new CalendarExchange(0, null, "", "", FailureKind.LOCAL_DEFECT);
    }
  }

  private static boolean isBlank(String text) {
    return text.codePoints().allMatch(ch -> Character.isWhitespace(ch) || Character.isSpaceChar(ch) || ch == 0x85);
  }

  private static boolean validGuests(List<EventAttendeeInput> guests) {
    Set<String> addresses = new HashSet<>();
    return guests.stream().allMatch(guest -> guest != null && ADDRESS.matcher(guest.email).matches()
        && addresses.add(guest.email.toLowerCase(Locale.ROOT)));
  }

  private static boolean validNotifications(String value) {
    return value.isEmpty() || "none".equals(value) || "all".equals(value) || "externalOnly".equals(value);
  }

  private static boolean validTimes(EventDateTime start, EventDateTime end) {
    if (start == null || end == null || !CalendarValues.isBoundary(start) || !CalendarValues.isBoundary(end))
      return false;
    if (!start.date.isEmpty() && !end.date.isEmpty())
      return start.timeZone.isEmpty() && end.timeZone.isEmpty() && start.date.compareTo(end.date) < 0;
    return start.date.isEmpty() && end.date.isEmpty()
        && !start.timeZone.isEmpty() && CalendarValues.isZone(start.timeZone)
        && !end.timeZone.isEmpty() && CalendarValues.isZone(end.timeZone)
        && CalendarValues.instant(end.dateTime).isAfter(CalendarValues.instant(start.dateTime));
  }

  private static boolean isApplied(Event event, UpdateEventInput input) {
    if (input.summary != null && !input.summary.equals(event.summary)
        || input.description != null && !input.description.equals(event.description)
        || input.start != null && (!sameBoundary(event.start, input.start) || !sameBoundary(event.end, input.end)))
      return false;
    if (input.attendees == null) return true;
    if (input.attendees.size() != event.attendees.size()) return false;
    Map<String, Boolean> desired = new HashMap<>();
    for (EventAttendeeInput guest : input.attendees) desired.put(guest.email.toLowerCase(Locale.ROOT), guest.isOptional);
    return event.attendees.stream().allMatch(guest ->
        Boolean.valueOf(guest.isOptional).equals(desired.get(guest.email.toLowerCase(Locale.ROOT))));
  }

  private static boolean sameBoundary(EventDateTime current, EventDateTime requested) {
    if (!current.date.isEmpty() || !requested.date.isEmpty()) return current.date.equals(requested.date);
    return current.timeZone.equals(requested.timeZone)
        && CalendarValues.instant(requested.dateTime).equals(CalendarValues.instant(current.dateTime));
  }

  private static ObjectNode patchBoundary(EventDateTime boundary) {
    ObjectNode value = CalendarClient.JSON.createObjectNode();
    if (boundary.date.isEmpty())
      return value.putNull("date").put("dateTime", boundary.dateTime).put("timeZone", boundary.timeZone);
    return value.put("date", boundary.date).putNull("dateTime").putNull("timeZone");
  }

  private static ArrayNode encodeGuests(List<EventAttendeeInput> guests) {
    ArrayNode result = CalendarClient.JSON.createArrayNode();
    for (EventAttendeeInput guest : guests) {
      ObjectNode item = result.addObject().put("email", guest.email);
      if (guest.isOptional) item.put("optional", true);
    }
    return result;
  }

  private static String requestTarget(String path, String updates, boolean conference) {
    Map<String, String> query = new TreeMap<>();
    if (conference) query.put("conferenceDataVersion", "1");
    query.put("sendUpdates", updates);
    return CalendarClient.withQuery(path, query);
  }
}
