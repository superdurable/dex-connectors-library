// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.*;
import io.superdurable.dex.exceptions.FlowNotFoundException;
import io.superdurable.dexconnectors.sdk.ConnectorUIUnit;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class EventChangedFlowTest {
  private static final String CALENDAR = "team@group.calendar.google.com";
  private static final String CONNECTION = EventChangedFlow.CONNECTION_NAME;
  private static final String BINDING = EventChangedFlow.BINDING_NAME;
  private static final String CREATED = "2026-03-02T09:00:00Z";
  private static final String UPDATED = "2026-03-02T09:00:02Z";
  private static final String ACCESS = "calendar-trigger-fixture-token";
  private static final PollCursorKey CURSOR = new PollCursorKey("google-calendar", CONNECTION, "eventChanged", BINDING);
  private static final TriggerInboxKey INBOX = new TriggerInboxKey("google-calendar", CONNECTION, "eventChanged", BINDING);

  @Test
  void pickerSavesCalendarIdentityAndDefaultsToPrimary() {
    ConnectorUIUnit field = EventChangedFlow.eventChangedBinding().getConfigurationUI().getUnits().get(0);
    assertEquals("calendarPicker", field.getUnitId());
    assertFalse(field.isRequired());
    assertEquals(2, field.getBindings().size());
    assertEquals("calendarId", field.getBindings().get(0).getPort());
    assertEquals("/calendarId", field.getBindings().get(0).getJsonPointer());
    assertEquals("calendarName", field.getBindings().get(1).getPort());
    assertEquals("/calendarName", field.getBindings().get(1).getJsonPointer());
    assertTrue(field.getDescription().contains("https://calendar.google.com"));
    assertTrue(field.getDescription().contains("Integrate calendar"));
    assertTrue(field.getDescription().contains("primary calendar"));
    assertTrue(field.getDescription().contains("Restart the Worker"));
    assertEquals("primary", new EventChangedTriggerConfiguration(null, null).watchedCalendarId());
    assertThrows(IllegalArgumentException.class, () -> new EventChangedTriggerConfiguration(" primary", ""));
  }

  @Test
  @Tag("dex-dev")
  void resumesTheGoCompatibleCursorAndInboxAcrossAWorkerRestart(@TempDir Path directory) throws Exception {
    CalendarFixture fixture = new CalendarFixture(UUID.randomUUID().toString());
    HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    server.createContext("/", fixture::handle);
    server.start();
    try {
      SavedProject project = new SavedProject("http://127.0.0.1:" + server.getAddress().getPort() + "/calendar/v3");
      String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
      Registry registry = new Registry(Collections.<Flow<?>>singletonList(new EventChangedFlow()));
      try (BlobCache cache = BlobCache.open(new BlobCacheConfig(directory.resolve("observer").toString(), 16L << 20));
          Client observer = new Client(registry, cache, new ClientOptions(address))) {
        LoadedProject first = project.open();
        withWorker(first, directory.resolve("seed"), () -> {
          PollCursorState baseline = awaitCommit(first.pollCursorStore(CURSOR), 1);
          assertEquals(cursor("first\\u0026token"), baseline.getToken());
          assertAbsent(observer, fixture.baseline);
        });
        LoadedProject second = project.open();
        seedPending(second, fixture.pending);
        withWorker(second, directory.resolve("resumed"), () -> {
          assertChange(observer, fixture.pending, "", "", "cancelled", "cancelled");
          PollCursorState reset = awaitCommit(second.pollCursorStore(CURSOR), 4);
          assertEquals(cursor("after-reset"), reset.getToken());
          assertEquals(1, reset.getResetCount());
          assertNotNull(reset.getLastResetAtUnixMs());
          assertChange(observer, fixture.created, "created-etag", CREATED, "confirmed", "created");
          assertChange(observer, fixture.updated, "updated-etag", UPDATED, "confirmed", "updated");
          assertChange(observer, fixture.cancelled, "", "", "cancelled", "cancelled");
        });
        LoadedProject third = project.open();
        withWorker(third, directory.resolve("after-reset"), () ->
            assertEquals(cursor("after-restart"), awaitCommit(third.pollCursorStore(CURSOR), 5).getToken()));
        assertAbsent(observer, fixture.baseline);
        assertTrue(third.triggerInbox(INBOX).pending().isEmpty());
        fixture.verify();
      }
    } finally {
      server.stop(0);
    }
  }

  private static void seedPending(LoadedProject project, String pendingId) throws Exception {
    Event cancelled = CalendarResponses.event(CalendarClient.JSON.createObjectNode()
        .put("id", pendingId).put("status", "cancelled"), CALENDAR);
    String eventId = triggerId(pendingId, "", "", "cancelled");
    TriggerEvent<EventChangedEvent> delivery = new TriggerEvent<>(
        eventId, Instant.parse(CREATED).atOffset(ZoneOffset.UTC),
        new EventChangedEvent(CALENDAR, EventChangeKind.CANCELLED, cancelled));
    project.triggerInbox(INBOX).add(new PendingTriggerEvent(eventId, TriggerEventCodec.encodeTriggerEvent(delivery, null)));
  }

  private static String cursor(String token) {
    return "{\"calendarId\":\"" + CALENDAR + "\",\"syncToken\":\"" + token + "\"}";
  }

  private static void withWorker(LoadedProject project, Path cache, CheckedAction action) throws Exception {
    TriggerContext context = new TriggerContext();
    FutureTask<Void> running = new FutureTask<>(() -> {
      EventChangedFlow.serve(project, context, cache);
      return null;
    });
    new Thread(running, "google-calendar-event-changed-test").start();
    try {
      action.run();
    } finally {
      context.getCancellation().cancel();
      running.get(25, TimeUnit.SECONDS);
    }
  }

  private static PollCursorState awaitCommit(PollCursorStore cursor, long count) throws Exception {
    long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
    while (System.nanoTime() < deadline) {
      PollCursorState state = cursor.readPollCursor().getState();
      if (state != null && state.getCommitCount() >= count) return state;
      TimeUnit.MILLISECONDS.sleep(30);
    }
    return fail("Google Calendar did not reach cursor commit " + count);
  }

  private static void assertChange(Client observer, String providerId, String etag, String updated,
      String providerStatus, String kind) throws Exception {
    String eventId = triggerId(providerId, etag, updated, providerStatus);
    String flowId = "google-calendar-event-change-" + eventId;
    long deadline = System.nanoTime() + Duration.ofSeconds(15).toNanos();
    while (true) {
      try {
        FlowResult result = observer.waitForFlow(flowId, Duration.ofSeconds(2));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        EventChangedFlow.CalendarChangeInput output = result.getSingleOutput(EventChangedFlow.CalendarChangeInput.class);
        assertEquals(eventId, output.triggerEventId);
        assertEquals(providerId, output.eventId);
        assertEquals(CALENDAR, output.calendarId);
        assertEquals(kind, output.changeKind);
        return;
      } catch (FlowNotFoundException waiting) {
        if (System.nanoTime() >= deadline) throw waiting;
        TimeUnit.MILLISECONDS.sleep(30);
      }
    }
  }

  private static void assertAbsent(Client observer, String baselineId) throws Exception {
    String flowId = "google-calendar-event-change-" + triggerId(baselineId, "", "", "confirmed");
    assertThrows(FlowNotFoundException.class, () -> observer.waitForFlow(flowId, Duration.ofSeconds(1)));
  }

  private static String triggerId(String id, String etag, String updated, String status) throws Exception {
    String wire = String.join("\0", CALENDAR, id, etag, updated, status);
    byte[] digest = MessageDigest.getInstance("SHA-256").digest(wire.getBytes(StandardCharsets.UTF_8));
    StringBuilder result = new StringBuilder("gcal-");
    for (int index = 0; index < 16; index++) result.append(String.format(Locale.ROOT, "%02x", digest[index]));
    return result.toString();
  }

  private interface CheckedAction {
    void run() throws Exception;
  }

  private static final class SavedProject {
    private final InMemoryObjectStore storage = new InMemoryObjectStore();
    private final Scope scope = new Scope("calendar-sync", "preview");
    private final SnapshotRef snapshot;

    SavedProject(String endpoint) throws Exception {
      ObjectNode config = CalendarClient.JSON.createObjectNode().put("endpoint", endpoint)
          .put("pollInterval", Duration.ofSeconds(5).toNanos());
      ObjectNode binding = CalendarClient.JSON.createObjectNode().put("connectorId", "google-calendar")
          .put("connectionName", CONNECTION).put("triggerName", "eventChanged").put("bindingName", BINDING);
      binding.putObject("configuration").put("calendarId", CALENDAR).put("calendarName", "Team");
      ConfigurationStore configs = new ConfigurationStore(storage, scope);
      configs.writeConfiguration(0, Configuration.newBuilder(scope, 1)
          .addConnection(new ConnectionConfiguration("google-calendar", CONNECTION, "example", "google", config))
          .addTriggerBinding(binding).build());
      snapshot = configs.freezeConfiguration(1);
      new ConnectionStore(storage, scope).replaceCredential(new ConnectionKey("google-calendar", CONNECTION), 0,
          new CredentialMaterial(CalendarClient.JSON.createObjectNode().put("access_token", ACCESS),
              Rfc3339NanoTimestamp.fromInstant(Instant.now().plus(Duration.ofHours(1))), "oauth2"));
    }

    LoadedProject open() throws IOException {
      return ProjectConfigurationLoader.loadProjectFromObjectStore(storage, scope, snapshot, null);
    }
  }

  private static final class CalendarFixture {
    final String baseline, pending, created, updated, cancelled;
    private final List<Exchange> exchanges = new ArrayList<>();
    private int next;
    private Throwable failure;
    private long rateLimitedAt;

    CalendarFixture(String run) {
      this.baseline = "baseline-" + run;
      this.pending = "pending-" + run;
      this.created = "created-" + run;
      this.updated = "updated-" + run;
      this.cancelled = "cancelled-" + run;

      ObjectNode seed = page("nextPageToken", "full-page");
      seed.putArray("items").add(event(baseline));
      exchanges.add(new Exchange("maxResults=250", 200, seed));
      exchanges.add(new Exchange("maxResults=250&pageToken=full-page", 200, page("nextSyncToken", "first&token")));
      exchanges.add(new Exchange("maxResults=250&syncToken=first%26token", 429, CalendarClient.JSON.createObjectNode()));
      ObjectNode changes = page("nextPageToken", "incremental-page");
      changes.putArray("items").add(event(created).put("etag", "created-etag").put("created", CREATED).put("updated", CREATED));
      exchanges.add(new Exchange("maxResults=250&syncToken=first%26token", 200, changes));
      ObjectNode nextPage = page("nextSyncToken", "after-changes");
      nextPage.putArray("items")
          .add(event(updated).put("etag", "updated-etag").put("created", CREATED).put("updated", UPDATED))
          .add(CalendarClient.JSON.createObjectNode().put("id", cancelled).put("status", "cancelled"));
      exchanges.add(new Exchange("maxResults=250&pageToken=incremental-page&syncToken=first%26token", 200, nextPage));
      exchanges.add(new Exchange("maxResults=250&syncToken=after-changes", 410, CalendarClient.JSON.createObjectNode()));
      ObjectNode reset = page("nextSyncToken", "after-reset");
      reset.putArray("items").add(event(baseline));
      exchanges.add(new Exchange("maxResults=250", 200, reset));
      exchanges.add(new Exchange("maxResults=250&syncToken=after-reset", 200, page("nextSyncToken", "after-restart")));
    }

    synchronized void verify() {
      if (failure != null) throw new AssertionError("Google Calendar fixture", failure);
      assertEquals(exchanges.size(), next);
    }

    synchronized void handle(HttpExchange request) throws IOException {
      try {
        assertTrue(next < exchanges.size(), "unexpected Calendar request");
        Exchange expected = exchanges.get(next++);
        assertEquals("GET", request.getRequestMethod());
        assertEquals("/calendar/v3/calendars/" + CALENDAR + "/events", request.getRequestURI().getPath());
        assertEquals("Bearer " + ACCESS, request.getRequestHeaders().getFirst("Authorization"));
        assertEquals(expected.query, request.getRequestURI().getRawQuery());
        if (expected.status == 429) {
          rateLimitedAt = System.nanoTime();
          request.getResponseHeaders().set("Retry-After", "1");
        } else if (rateLimitedAt != 0) {
          assertTrue(System.nanoTime() - rateLimitedAt >= Duration.ofMillis(950).toNanos());
          rateLimitedAt = 0;
        }
        byte[] body = CalendarClient.JSON.writeValueAsBytes(expected.body);
        request.sendResponseHeaders(expected.status, body.length);
        request.getResponseBody().write(body);
      } catch (AssertionError | RuntimeException error) {
        failure = error;
        request.sendResponseHeaders(403, -1);
      } finally {
        request.close();
      }
    }

    private static ObjectNode page(String key, String token) {
      return CalendarClient.JSON.createObjectNode().put(key, token);
    }

    private static ObjectNode event(String id) {
      ObjectNode event = CalendarClient.JSON.createObjectNode().put("id", id).put("status", "confirmed");
      event.putObject("start").put("date", "2026-03-03");
      event.putObject("end").put("date", "2026-03-04");
      return event;
    }
  }

  private static final class Exchange {
    final String query;
    final int status;
    final ObjectNode body;

    Exchange(String query, int status, ObjectNode body) {
      this.query = query;
      this.status = status;
      this.body = body;
    }
  }
}
