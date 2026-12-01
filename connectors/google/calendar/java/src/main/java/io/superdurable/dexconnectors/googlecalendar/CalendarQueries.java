// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.function.*;

final class CalendarQueries {
  private CalendarQueries() {}

  static Query<ListEventsInput, ListEventsOutput> listEvents(CalendarClient client) {
    return new CalendarQuery<>(
        client, "listEvents", CalendarResponses.EMPTY_PAGE, true,
        input -> CalendarValues.isIdentifier(input.calendarId)
            && CalendarValues.isWindow(input.timeMin, input.timeMax)
            && CalendarValues.isZone(input.timeZone)
            && input.pageSize >= 0 && input.pageSize <= 250,
        (session, input) -> {
          Map<String, String> query = new TreeMap<>();
          query.put("singleEvents", "true");
          query.put("orderBy", "startTime");
          query.put("showDeleted", "false");
          query.put("timeMin", input.timeMin);
          query.put("timeMax", input.timeMax);
          query.put("maxResults", Long.toString(input.pageSize == 0 ? 50 : input.pageSize));
          query.put("q", input.query);
          query.put("pageToken", input.pageToken);
          query.put("timeZone", input.timeZone);
          String path = CalendarClient.withQuery(CalendarClient.calendarPath(input.calendarId) + "/events", query);
          return session.send("GET", path, null, "");
        },
        CalendarResponses::eventPage,
        (result, receipt) -> QueryAttempt.branch("listed", result, receipt, null), result -> "");
  }

  static Query<GetEventInput, Event> getEvent(CalendarClient client) {
    return new CalendarQuery<>(
        client, "getEvent", CalendarResponses.EMPTY_EVENT, true,
        input -> CalendarValues.isIdentifier(input.calendarId) && CalendarValues.isIdentifier(input.eventId)
            && CalendarValues.isZone(input.timeZone),
        (session, input) -> {
          String path = CalendarClient.withQuery(CalendarClient.eventPath(input.calendarId, input.eventId),
              Collections.singletonMap("timeZone", input.timeZone));
          return session.send("GET", path, null, "");
        },
        (document, input) -> CalendarResponses.event(document, input.calendarId),
        (result, receipt) -> QueryAttempt.branch("found", result, receipt, null), result -> result.id);
  }

  static Query<QueryFreeBusyInput, QueryFreeBusyOutput> queryFreeBusy(CalendarClient client) {
    return new CalendarQuery<>(
        client, "queryFreeBusy", CalendarResponses.EMPTY_AVAILABILITY, false,
        CalendarQueries::isFreeBusyInput,
        (session, input) -> {
          ObjectNode payload = CalendarClient.JSON.createObjectNode()
              .put("timeMin", input.timeMin).put("timeMax", input.timeMax);
          if (!input.timeZone.isEmpty()) payload.put("timeZone", input.timeZone);
          ArrayNode items = payload.putArray("items");
          for (String calendar : input.calendarIds) items.addObject().put("id", calendar);
          return session.send("POST", "/freeBusy", payload.toString().getBytes(StandardCharsets.UTF_8), "");
        },
        CalendarResponses::availability,
        (result, receipt) -> {
          if (result.calendars.stream().anyMatch(calendar -> !calendar.errors.isEmpty()))
            return QueryAttempt.branch("incomplete", result, receipt, CalendarClient.failure(
                "queryFreeBusy", FailureKind.PROVIDER_REJECTION, "Google Calendar could not report every calendar"));
          return QueryAttempt.branch("queried", result, receipt, null);
        }, result -> "");
  }

  private static boolean isFreeBusyInput(QueryFreeBusyInput input) {
    Set<String> ids = new HashSet<>();
    return !input.calendarIds.isEmpty() && input.calendarIds.size() <= 50
        && input.calendarIds.stream().allMatch(id -> CalendarValues.isIdentifier(id) && ids.add(id))
        && CalendarValues.isWindow(input.timeMin, input.timeMax)
        && CalendarValues.isZone(input.timeZone);
  }

  @FunctionalInterface
  private interface Exchange<I> {
    CalendarExchange execute(CalendarClient.Session session, I input) throws IOException, InterruptedException;
  }

  private static final class CalendarQuery<I, O> implements Query<I, O> {
    private final CalendarClient client;
    private final String name;
    private final O empty;
    private final QueryDefinition definition;
    private final boolean recognizesMissing;
    private final Predicate<I> isValid;
    private final Exchange<I> send;
    private final BiFunction<JsonNode, I, O> decode;
    private final BiFunction<O, Receipt, QueryAttempt<O>> complete;
    private final Function<O, String> providerObjectId;

    CalendarQuery(CalendarClient client, String name, O empty, boolean recognizesMissing,
        Predicate<I> isValid, Exchange<I> send, BiFunction<JsonNode, I, O> decode,
        BiFunction<O, Receipt, QueryAttempt<O>> complete, Function<O, String> providerObjectId) {
      this.client = client;
      this.name = name;
      this.empty = empty;
      this.recognizesMissing = recognizesMissing;
      this.isValid = isValid;
      this.send = send;
      this.decode = decode;
      this.complete = complete;
      this.providerObjectId = providerObjectId;
      this.definition = CalendarClient.definition(name, QueryDefinition.class);
      this.definition.validate();
    }

    @Override
    public QueryDefinition definition() {
      return definition;
    }

    @Override
    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
      if (input == null || !isValid.test(input))
        return failure("defect", FailureKind.VALIDATION, "Invalid Google Calendar query input", Receipt.empty());
      CalendarClient.Session session;
      try {
        session = client.open(call);
      } catch (IOException | RuntimeException unavailable) {
        return retry(FailureKind.AUTHENTICATION, Duration.ZERO);
      }
      if (session == null)
        return failure("defect", FailureKind.AUTHENTICATION, "Google Calendar credentials are unavailable", Receipt.empty());
      CalendarExchange response;
      try {
        response = send.execute(session, input);
      } catch (IOException unavailable) {
        return retry(FailureKind.AVAILABILITY, Duration.ZERO);
      } catch (IllegalArgumentException invalid) {
        return failure("defect", FailureKind.LOCAL_DEFECT, "Invalid Google Calendar request", Receipt.empty());
      }
      Receipt receipt = session.receipt(response, "");
      if (response.problem != null)
        return failure("invalidResponse", response.problem, "Google Calendar returned an unusable response", receipt);
      if (recognizesMissing && response.missing())
        return failure("notFound", FailureKind.NOT_FOUND, "Google Calendar resource was not found", receipt);
      if (!response.succeeded()) {
        if (response.retryable()) return retry(response.kind(), response.retryDelay());
        return failure("providerRejected", response.kind(), "Google Calendar rejected the request", receipt);
      }
      try {
        O result = decode.apply(response.document, input);
        return complete.apply(result, session.receipt(response, providerObjectId.apply(result)));
      } catch (IllegalArgumentException invalid) {
        return failure("invalidResponse", FailureKind.PROTOCOL, "Google Calendar returned invalid data", receipt);
      }
    }

    private QueryAttempt<O> failure(String branch, FailureKind kind, String detail, Receipt receipt) {
      return QueryAttempt.branch(branch, empty, receipt, CalendarClient.failure(name, kind, detail));
    }

    private QueryAttempt<O> retry(FailureKind kind, Duration delay) {
      return QueryAttempt.retry(CalendarClient.failure(name, kind, "Google Calendar request could not complete"),
          delay == null ? Duration.ZERO : delay);
    }
  }
}
