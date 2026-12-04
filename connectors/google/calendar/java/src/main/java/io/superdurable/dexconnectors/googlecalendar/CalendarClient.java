// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/** Google Calendar API client with a credential source scoped to the bound connection. */
public final class CalendarClient {
  static final String CONNECTOR = "google-calendar";
  static final String PROVIDER = "google";
  static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String ENDPOINT = "https://www.googleapis.com/calendar/v3";
  private static final Duration DEFAULT_POLL_INTERVAL = Duration.ofSeconds(30);
  private static final Duration TIMEOUT = Duration.ofSeconds(25);
  private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
  private static final JsonNode AUTH = resource("refresh-authorization.json");

  final Duration pollInterval;
  final CalendarPollQuota pollQuota = new CalendarPollQuota();
  private final String endpoint;
  private final long responseLimit;
  private final ProviderHttpTransport transport;
  private final CredentialProvider<CalendarCredentials> credentials;
  private final ManifestCredentialRefreshDriver<CalendarCredentials> refresh;

  /** Use an explicit API endpoint, credential source and transport for provider and token requests. */
  public CalendarClient(String endpoint, long maxResponseBytes,
      CredentialProvider<CalendarCredentials> credentials, ProviderHttpTransport transport) {
    this(endpoint, maxResponseBytes, credentials, transport, transport);
  }

  /** Supply separate API and token transports. An empty endpoint and zero byte limit use the manifest defaults. */
  public CalendarClient(String endpoint, long maxResponseBytes,
      CredentialProvider<CalendarCredentials> credentials, ProviderHttpTransport transport,
      ProviderHttpTransport tokenTransport) {
    this(endpoint, maxResponseBytes, DEFAULT_POLL_INTERVAL, credentials, transport, tokenTransport);
  }

  /**
   * Bind explicit transports and a poll interval. Zero uses the manifest default. A nonzero
   * interval must be at least five seconds and fit in a signed count of nanoseconds.
   */
  public CalendarClient(String endpoint, long maxResponseBytes, Duration pollInterval,
      CredentialProvider<CalendarCredentials> credentials, ProviderHttpTransport transport,
      ProviderHttpTransport tokenTransport) {
    this.pollInterval = pollInterval.isZero() ? DEFAULT_POLL_INTERVAL : pollInterval;
    if (this.pollInterval.toNanos() < Duration.ofSeconds(5).toNanos())
      throw new IllegalArgumentException("Google Calendar poll interval must be at least five seconds");
    this.endpoint = ProviderHttp.validateBaseUrl(CalendarValues.firstNonempty(endpoint, ENDPOINT));
    if (maxResponseBytes < 0) throw new IllegalArgumentException("Invalid Google Calendar response limit");
    this.responseLimit = maxResponseBytes == 0 ? 4L << 20 : maxResponseBytes;
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    this.refresh = new ManifestCredentialRefreshDriver<>(
        "Google Calendar", AUTH, CalendarCredentials.FIELDS, Objects.requireNonNull(tokenTransport),
        Collections.emptyMap(), Instant::now);
  }

  /** Bind a named Google Calendar connection with project-managed credential refresh. */
  public static CalendarClient fromProject(LoadedProject project, String name) {
    ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
        .filter(config -> CONNECTOR.equals(config.getConnectorId()) && name.equals(config.getConnectionName()))
        .findFirst().orElseThrow(() -> new IllegalArgumentException("Google Calendar connection is missing"));
    String method = CalendarValues.text(connection.getAuthMethodId());
    if (!PROVIDER.equals(connection.getProvider())
        || !(method.isEmpty() || "google-oauth".equals(method) || "workspace-domain-delegation".equals(method)))
      throw new IllegalArgumentException("Google Calendar provider or authorization method differs");
    String endpoint = ENDPOINT;
    long limit = 0;
    long pollNanos = 0;
    Iterator<Map.Entry<String, JsonNode>> fields = connection.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "endpoint":
          if (value.isNull()) break;
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Google Calendar endpoint");
          endpoint = CalendarValues.firstNonempty(value.textValue(), ENDPOINT);
          break;
        case "maxResponseBytes":
          limit = optionalInteger(value, "Invalid Google Calendar response limit");
          break;
        case "pollInterval":
          pollNanos = optionalInteger(value, "Invalid Google Calendar poll interval");
          break;
        default:
          throw new IllegalArgumentException("Unknown Google Calendar setting");
      }
    }
    AddressPolicy policy = endpoint.regionMatches(true, 0, "http://", 0, 7)
        ? AddressPolicy.PRIVATE_NETWORK_HTTP : AddressPolicy.PUBLIC_HTTPS;
    return new CalendarClient(endpoint, limit, Duration.ofNanos(pollNanos), CalendarCredentials.fromProject(project, name, method),
        new ProviderHttpClient(TIMEOUT, policy), new ProviderHttpClient(TIMEOUT, AddressPolicy.PUBLIC_HTTPS));
  }

  /** Bind the Query that lists a page of events in a bounded window. */
  public Query<ListEventsInput, ListEventsOutput> listEvents() {
    return CalendarQueries.listEvents(this);
  }

  /** Bind the Query that reads a Calendar event by ID. */
  public Query<GetEventInput, Event> getEvent() {
    return CalendarQueries.getEvent(this);
  }

  /** Bind the Query that checks busy intervals across calendars. */
  public Query<QueryFreeBusyInput, QueryFreeBusyOutput> queryFreeBusy() {
    return CalendarQueries.queryFreeBusy(this);
  }

  /** Bind the Mutation that creates a Calendar event under a stable ID. */
  public Mutation<CreateEventInput, CreateEventOutput> createEvent() {
    return new CalendarMutations.CreateEvent(this);
  }

  /** Bind the Mutation that applies a conditional partial event update. */
  public Mutation<UpdateEventInput, UpdateEventOutput> updateEvent() {
    return new CalendarMutations.UpdateEvent(this);
  }

  Session open(Call call) throws IOException, InterruptedException {
    CalendarCredentials keys;
    try {
      keys = Credentials.resolveCredential(credentials, call, refresh);
    } catch (ReauthorizationRequiredException | ObjectNotFoundException
        | ConnectionNotSelectedException | CredentialBrokerRejectedException
        | IllegalArgumentException terminal) {
      return null;
    }
    return keys == null || !keys.canRead() ? null : new Session(call, keys);
  }

  final class Session {
    private final Call call;
    private final CalendarCredentials initial;
    private CalendarCredentials keys;

    Session(Call call, CalendarCredentials keys) {
      this.call = call;
      this.initial = keys;
      this.keys = keys;
    }

    CalendarExchange send(String method, String path, byte[] body, String etag)
        throws IOException, InterruptedException {
      CalendarExchange first = sendOnce(method, path, body, etag);
      if (first.status != 401 || first.problem != null
          || !(credentials instanceof RejectedCredentialRefreshingProvider)) return first;
      try {
        CalendarCredentials updated = Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
        if (updated == null || !updated.canRead()
            || !CalendarCredentials.FIELDS.readAuthMethodId(updated).equals(CalendarCredentials.FIELDS.readAuthMethodId(keys)))
          return first;
        keys = updated;
      } catch (IOException | RuntimeException unavailable) {
        return first;
      }
      return sendOnce(method, path, body, etag);
    }

    Receipt receipt(CalendarExchange response, String eventId) {
      if (response.status == 0) return Receipt.empty();
      return new Receipt(call.getId(), CONNECTOR, Rfc3339NanoTimestamp.now(), call.getIdempotencyKey(),
          reflects(eventId) ? "" : eventId, response.requestId, Collections.emptyMap());
    }

    private CalendarExchange sendOnce(String method, String path, byte[] body, String etag)
        throws IOException, InterruptedException {
      ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, endpoint + path)
          .header("Authorization", "Bearer " + keys.accessToken.reveal())
          .header("Accept", "application/json");
      if (body != null) request.header("Content-Type", "application/json").body(body);
      if (!etag.isEmpty()) request.header("If-Match", etag);
      try (ProviderHttpResponse response = transport.send(request.build())) {
        int status = response.getStatusCode();
        ProviderHttpHeaders headers = response.getHeaders();
        String requestId = requestId(headers);
        String retryAfter = CalendarValues.text(headers.first("Retry-After"));
        byte[] content;
        try {
          content = response.readBoundedBody(responseLimit);
        } catch (BodyTooLargeException tooLarge) {
          return new CalendarExchange(status, null, requestId, retryAfter, FailureKind.RESPONSE_TOO_LARGE);
        }
        if (reflects(new String(content, StandardCharsets.UTF_8)))
          return new CalendarExchange(status, null, requestId, retryAfter, FailureKind.PROTOCOL);
        JsonNode document = null;
        try {
          document = JSON.readTree(content);
        } catch (IOException malformedJson) {
          // Status still classifies unsuccessful responses with non-JSON bodies.
        }
        if (document != null && reflects(document))
          return new CalendarExchange(status, null, requestId, retryAfter, FailureKind.PROTOCOL);
        return new CalendarExchange(status, document, requestId, retryAfter, null);
      }
    }

    private String requestId(ProviderHttpHeaders headers) {
      for (String name : Arrays.asList("X-Goog-Request-Id", "X-Request-Id")) {
        String value = headers.first(name);
        if (value != null && !value.isEmpty() && value.length() <= 128
            && value.chars().allMatch(ch -> ch >= 33 && ch <= 126) && !reflects(value))
          return value;
      }
      return "";
    }

    private boolean reflects(String value) {
      return keys.containsSecret(value) || initial != keys && initial.containsSecret(value);
    }

    private boolean reflects(JsonNode value) {
      if (value.isTextual()) return reflects(value.textValue());
      if (value.isObject()) {
        Iterator<Map.Entry<String, JsonNode>> entries = value.fields();
        while (entries.hasNext()) {
          Map.Entry<String, JsonNode> entry = entries.next();
          if (reflects(entry.getKey()) || reflects(entry.getValue())) return true;
        }
      } else if (value.isArray()) {
        for (JsonNode entry : value) if (reflects(entry)) return true;
      }
      return false;
    }
  }

  static <D> D definition(String operation, Class<D> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(operation), type);
    } catch (IOException invalid) {
      throw new IllegalStateException("Invalid Google Calendar operation definition", invalid);
    }
  }

  static Failure failure(String operation, FailureKind kind, String reason) {
    return new Failure(kind, CONNECTOR, operation, reason);
  }

  static String calendarPath(String calendar) {
    return "/calendars/" + escapeSegment(calendar);
  }

  static String eventPath(String calendar, String event) {
    return calendarPath(calendar) + "/events/" + escapeSegment(event);
  }

  static String withQuery(String path, Map<String, String> entries) {
    StringJoiner query = new StringJoiner("&");
    entries.forEach((key, value) -> { if (!value.isEmpty()) query.add(key + "=" + queryEscape(value)); });
    return query.length() == 0 ? path : path + "?" + query;
  }

  private static String queryEscape(String value) {
    try {
      return URLEncoder.encode(value, StandardCharsets.UTF_8.name()).replace("*", "%2A").replace("%7E", "~");
    } catch (UnsupportedEncodingException impossible) {
      throw new AssertionError(impossible);
    }
  }

  private static String escapeSegment(String value) {
    return queryEscape(value).replace("+", "%20").replace("%24", "$").replace("%26", "&")
        .replace("%2B", "+").replace("%3A", ":").replace("%3D", "=").replace("%40", "@");
  }

  private static long optionalInteger(JsonNode value, String message) {
    if (value.isNull() || value.isTextual() && value.textValue().isEmpty()) return 0;
    if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
      throw new IllegalArgumentException(message);
    return value.longValue();
  }

  private static JsonNode resource(String name) {
    try (InputStream input = CalendarClient.class.getResourceAsStream("/META-INF/dex-connectors/google/calendar/" + name)) {
      return JSON.readTree(Objects.requireNonNull(input));
    } catch (IOException invalid) {
      throw new IllegalStateException("Invalid Google Calendar package resources", invalid);
    }
  }
}
