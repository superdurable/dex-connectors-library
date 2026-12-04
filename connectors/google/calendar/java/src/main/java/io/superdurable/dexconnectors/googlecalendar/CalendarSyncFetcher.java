// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.calendar.GeneratedTriggerBindings;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.projectconfig.PollCursorState;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.*;

final class CalendarSyncFetcher {
  private static final int MAX_BASELINE_PAGES = 4000;
  private static final int MAX_CHANGES_PER_PAGE = 500;
  private final CalendarClient client;
  private final Call call;
  private final String calendarId;

  CalendarSyncFetcher(CalendarClient client, ConnectionRef connection, EventChangedTriggerConfiguration configuration) {
    this.client = client;
    this.call = TriggerCredentialCalls.newTriggerCredentialCall(
        connection, GeneratedTriggerBindings.eventChangedTriggerDefinition().getTrigger());
    this.calendarId = configuration.watchedCalendarId();
  }

  Page fetch(TriggerContext context, PollCursorState state) throws IOException, InterruptedException {
    if (state == null) return seed(context);
    JsonNode position;
    try {
      position = CalendarClient.JSON.readTree(state.getToken());
    } catch (IOException invalid) {
      throw new InvalidCursor();
    }
    if (position == null || !position.isObject() || !calendarId.equals(position.path("calendarId").textValue()))
      throw new InvalidCursor();
    JsonNode sync = position.path("syncToken");
    JsonNode page = position.path("pageToken");
    String syncToken = sync.textValue();
    if (syncToken == null || syncToken.isEmpty() || !(page.isMissingNode() || page.isNull() || page.isTextual()))
      throw new InvalidCursor();
    String pageToken = CalendarValues.text(page.textValue());
    return fetchChanges(context, syncToken, pageToken);
  }

  private Page seed(TriggerContext context) throws IOException, InterruptedException {
    String pageToken = "";
    Set<String> requested = new HashSet<>();
    for (int index = 0; index < MAX_BASELINE_PAGES; index++) {
      JsonNode document = list(context, "", pageToken);
      String nextSyncToken = token(document, "nextSyncToken");
      String nextPage = token(document, "nextPageToken");
      if (!nextSyncToken.isEmpty()) return page(nextSyncToken, "", Collections.emptyList());
      if (nextPage.isEmpty() || !requested.add(nextPage))
        throw new IOException("Google Calendar baseline has neither a fresh page token nor a sync token");
      pageToken = nextPage;
    }
    throw new IOException("Google Calendar baseline exceeded its page limit");
  }

  private Page fetchChanges(TriggerContext context, String syncToken, String pageToken)
      throws IOException, InterruptedException {
    JsonNode document = list(context, syncToken, pageToken);
    String nextPageToken = token(document, "nextPageToken");
    String nextSyncToken = token(document, "nextSyncToken");
    JsonNode items = document.path("items");
    if (items.size() > MAX_CHANGES_PER_PAGE)
      throw new IOException("Google Calendar sync page exceeded its event limit");
    List<TriggerEvent<EventChangedEvent>> events = new ArrayList<>();
    Instant now = Instant.now();
    try {
      for (JsonNode item : items)
        events.add(change(CalendarResponses.event(item, calendarId), now));
    } catch (IllegalArgumentException invalid) {
      throw new IOException("Google Calendar sync page has an invalid event");
    }
    if (!nextPageToken.isEmpty()) {
      if (nextPageToken.equals(pageToken))
        throw new IOException("Google Calendar repeated the current page token");
      return page(syncToken, nextPageToken, events);
    }
    if (nextSyncToken.isEmpty())
      throw new IOException("Google Calendar sync page has no continuation");
    return page(nextSyncToken, "", events);
  }

  private JsonNode list(TriggerContext context, String syncToken, String pageToken)
      throws IOException, InterruptedException {
    client.pollQuota.await(context);
    CalendarClient.Session session = client.open(call);
    if (session == null) throw new IOException("Google Calendar Trigger credentials are unavailable");
    Map<String, String> query = new TreeMap<>();
    query.put("maxResults", "250");
    query.put("pageToken", pageToken);
    query.put("syncToken", syncToken);
    String path = CalendarClient.withQuery(CalendarClient.calendarPath(calendarId) + "/events", query);
    CalendarExchange response = session.send("GET", path, null, "");
    context.getCancellation().throwIfCancelled();
    if (response.problem != null) throw new IOException("Google Calendar sync response is unusable");
    if (response.status == 410 && !syncToken.isEmpty()) throw new InvalidCursor();
    if (!response.succeeded()) {
      if (response.throttled())
        throw new RateLimited(ProviderHttp.parseRetryAfter(response.retryAfter, Instant.now()));
      throw new IOException("Google Calendar sync request was unsuccessful");
    }
    JsonNode document = response.document;
    if (document == null || !document.isObject()) throw new IOException("Google Calendar sync page is malformed");
    JsonNode items = document.path("items");
    if (!(items.isMissingNode() || items.isNull() || items.isArray()))
      throw new IOException("Google Calendar sync items must be an array");
    return document;
  }

  private TriggerEvent<EventChangedEvent> change(Event event, Instant now) {
    String identity = String.join("\0", calendarId, event.id, event.etag, event.updated, event.status);
    String id = "gcal-" + GoCompatibleJson.sha256Hex(identity.getBytes(StandardCharsets.UTF_8)).substring(0, 32);
    Instant created = CalendarValues.instant(event.created);
    Instant updated = CalendarValues.instant(event.updated);
    EventChangeKind kind;
    if ("cancelled".equals(event.status)) {
      kind = EventChangeKind.CANCELLED;
    } else if (created != null && updated != null
        && Duration.between(created, updated).abs().compareTo(Duration.ofSeconds(1)) <= 0) {
      kind = EventChangeKind.CREATED;
    } else {
      kind = EventChangeKind.UPDATED;
    }
    Instant occurred = updated != null ? updated : created != null ? created : now;
    return new TriggerEvent<>(id, occurred.atOffset(ZoneOffset.UTC), new EventChangedEvent(calendarId, kind, event));
  }

  private Page page(String syncToken, String pageToken, List<TriggerEvent<EventChangedEvent>> events) {
    // Field order and escaping match the Go cursor document.
    ObjectNode cursor = CalendarClient.JSON.createObjectNode().put("calendarId", calendarId).put("syncToken", syncToken);
    if (!pageToken.isEmpty()) cursor.put("pageToken", pageToken);
    return new Page(new String(GoCompatibleJson.encode(cursor), StandardCharsets.UTF_8), events, !pageToken.isEmpty());
  }

  private static String token(JsonNode document, String field) throws IOException {
    JsonNode value = document.path(field);
    if (value.isMissingNode() || value.isNull()) return "";
    if (!value.isTextual()) throw new IOException("Google Calendar returned an invalid pagination token");
    return value.textValue();
  }

  static final class Page {
    final String token;
    final List<TriggerEvent<EventChangedEvent>> events;
    final boolean hasMore;

    Page(String token, List<TriggerEvent<EventChangedEvent>> events, boolean hasMore) {
      this.token = token;
      this.events = events;
      this.hasMore = hasMore;
    }
  }

  static final class InvalidCursor extends IOException {
    private static final long serialVersionUID = 1L;

    InvalidCursor() {
      super("Google Calendar sync cursor is expired or invalid");
    }
  }

  static final class RateLimited extends IOException {
    private static final long serialVersionUID = 1L;

    final Duration retryAfter;

    RateLimited(Duration retryAfter) {
      super("Google Calendar sync requests were rate limited");
      this.retryAfter = retryAfter;
    }
  }
}
