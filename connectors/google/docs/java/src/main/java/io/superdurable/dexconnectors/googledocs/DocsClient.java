// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.net.URLEncoder;
import java.time.*;
import java.util.*;

/** Read Google documents with a shared transport and per-attempt renewable credentials. */
public final class DocsClient {
  private static final ObjectMapper JSON = new ObjectMapper();
  private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
  private static final JsonNode AUTH = resource("refresh-authorization.json");
  private static final String ORIGIN = "https://docs.googleapis.com";
  private static final String DRIVE_ORIGIN = "https://www.googleapis.com";
  private final String endpoint, driveEndpoint;
  private final long limit;
  private final int textLimit;
  private final ProviderHttpTransport transport;
  private final CredentialProvider<DocsCredentials> credentials;
  private final ManifestCredentialRefreshDriver<DocsCredentials> refresh;

  /**
   * Supply the Docs origin, response and text byte limits, credential source and transport. Zero
   * limits use manifest defaults.
   */
  public DocsClient(
      String endpoint,
      long maxResponseBytes,
      int maxTextBytes,
      CredentialProvider<DocsCredentials> credentials,
      ProviderHttpTransport transport) {
    this(endpoint, DRIVE_ORIGIN, maxResponseBytes, maxTextBytes, credentials, transport);
  }

  /**
   * Use independently configured Docs and Drive origins with a shared Google credential provider.
   */
  public DocsClient(
      String endpoint,
      String driveEndpoint,
      long maxResponseBytes,
      int maxTextBytes,
      CredentialProvider<DocsCredentials> credentials,
      ProviderHttpTransport transport) {
    this.driveEndpoint =
        ProviderHttp.validateBaseUrl(driveEndpoint.isEmpty() ? DRIVE_ORIGIN : driveEndpoint);
    this.endpoint =
        ProviderHttp.validateBaseUrl(endpoint.isEmpty() ? ORIGIN : endpoint) + "/v1/documents";
    if (maxResponseBytes < 0 || maxTextBytes < 0 || maxTextBytes > 4194304)
      throw new IllegalArgumentException("Invalid Google Docs limits");
    limit = maxResponseBytes == 0 ? 8388608 : maxResponseBytes;
    textLimit = maxTextBytes == 0 ? 1048576 : maxTextBytes;
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    refresh =
        new ManifestCredentialRefreshDriver<>(
            "Google Docs",
            AUTH,
            DocsCredentials.FIELDS,
            transport,
            java.util.Collections.emptyMap(),
            Instant::now);
  }

  /** Bind a named Google Docs connection in Dex Web and its project-managed token refresh. */
  public static DocsClient fromProject(LoadedProject project, String name) {
    ConnectionConfiguration config =
        project.getConfiguration().getConnections().stream()
            .filter(
                e -> "google-docs".equals(e.getConnectorId()) && name.equals(e.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Google Docs connection is missing"));
    if (!"google".equals(config.getProvider()))
      throw new IllegalArgumentException("Google Docs provider differs");
    String endpoint = ORIGIN, driveEndpoint = DRIVE_ORIGIN;
    long limit = 0;
    int size = 0;
    Iterator<Map.Entry<String, JsonNode>> fields = config.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "driveEndpoint":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Drive endpoint");
          if (!value.textValue().isEmpty()) driveEndpoint = value.textValue();
          break;
        case "docsEndpoint":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Docs endpoint");
          if (!value.textValue().isEmpty()) endpoint = value.textValue();
          break;
        case "maxResponseBytes":
        case "maxTextBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Docs limit");
          if (field.getKey().equals("maxResponseBytes")) limit = value.longValue();
          else size = Math.toIntExact(value.longValue());
          break;
        default:
          throw new IllegalArgumentException("Unknown Docs setting");
      }
    }
    AddressPolicy policy =
        (endpoint.regionMatches(true, 0, "http://", 0, 7)
                || driveEndpoint.regionMatches(true, 0, "http://", 0, 7))
            ? AddressPolicy.PRIVATE_NETWORK_HTTP
            : AddressPolicy.PUBLIC_HTTPS;
    return new DocsClient(
        endpoint,
        driveEndpoint,
        limit,
        size,
        DocsCredentials.fromProject(project, name),
        new ProviderHttpClient(Duration.ofSeconds(25), policy));
  }

  private static JsonNode resource(String name) {
    try (InputStream input =
        DocsClient.class.getResourceAsStream("/META-INF/dex-connectors/google/docs/" + name)) {
      return JSON.readTree(Objects.requireNonNull(input));
    } catch (IOException invalid) {
      throw new IllegalStateException("Invalid Google Docs package", invalid);
    }
  }

  private static QueryDefinition definition(String name) {
    try {
      QueryDefinition d = JSON.treeToValue(DEFINITIONS.required(name), QueryDefinition.class);
      d.validate();
      return d;
    } catch (IOException invalid) {
      throw new IllegalStateException("Invalid Google Docs definition", invalid);
    }
  }

  static String escape(String value) {
    try {
      return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
    } catch (UnsupportedEncodingException impossible) {
      throw new AssertionError(impossible);
    }
  }

  private MutationDefinition mutationDefinition(String operation) {
    try {
      MutationDefinition value =
          JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
      value.validate();
      return value;
    } catch (IOException invalid) {
      throw new IllegalStateException("invalid Google Docs mutation definition", invalid);
    }
  }

  /** Create a Google document with duplicate detection across Dex attempts. */
  public Mutation<CreateDocumentInput, CreateDocumentOutput> createDocument() {
    return new CreateDocumentOperation(this, mutationDefinition("createDocument"), textLimit);
  }

  /** Bind the revision-guarded appendText operation to this Google Docs connection. */
  public Mutation<AppendTextInput, DocumentEditOutput> appendText() {
    return new GuardedDocumentMutation<>(
        this, "appendText", "appended", mutationDefinition("appendText"), textLimit);
  }

  /** Bind the revision-guarded replaceDocumentText operation to this Google Docs connection. */
  public Mutation<ReplaceDocumentTextInput, DocumentEditOutput> replaceDocumentText() {
    return new GuardedDocumentMutation<>(
        this,
        "replaceDocumentText",
        "replaced",
        mutationDefinition("replaceDocumentText"),
        textLimit);
  }

  /** Read the first tab of a Google document as Markdown or plain text. */
  public Query<GetDocumentTextInput, GetDocumentTextOutput> getDocumentText() {
    return new DocumentQuery();
  }

  private final class DocumentQuery implements Query<GetDocumentTextInput, GetDocumentTextOutput> {
    private final String name = "getDocumentText";
    private final QueryDefinition definition = DocsClient.definition(name);

    public QueryDefinition definition() {
      return definition;
    }

    QueryAttempt<GetDocumentTextOutput> failed(
        String branch, FailureKind kind, String reason, Receipt receipt) {
      return QueryAttempt.branch(
          branch,
          DocumentTextResponse.EMPTY,
          receipt,
          new Failure(kind, "google-docs", name, reason));
    }

    QueryAttempt<GetDocumentTextOutput> retry(FailureKind kind, Duration delay) {
      return QueryAttempt.retry(
          new Failure(kind, "google-docs", name, "Google Docs request could not complete"), delay);
    }

    public QueryAttempt<GetDocumentTextOutput> invoke(Call call, GetDocumentTextInput input)
        throws InterruptedException {
      String format = input == null || input.format.isEmpty() ? "markdown" : input.format;
      if (input == null
          || !DocsDocument.DRIVE_ID.matcher(input.documentId).matches()
          || !("markdown".equals(format) || "plainText".equals(format)))
        return failed(
            "defect",
            FailureKind.VALIDATION,
            "Invalid Google Docs document ID or format",
            Receipt.empty());
      String path =
          "/"
              + input.documentId
              + "?fields="
              + escape(
                  "documentId,title,revisionId,tabs(tabProperties/tabId,childTabs/tabProperties/tabId,documentTab(body,lists))")
              + "&includeTabsContent=true&suggestionsViewMode=PREVIEW_WITHOUT_SUGGESTIONS";
      DocumentSession session;
      try {
        session = openSession(call);
      } catch (IOException | RuntimeException unavailable) {
        return retry(FailureKind.AUTHENTICATION, Duration.ZERO);
      }
      if (session == null)
        return failed(
            "defect",
            FailureKind.AUTHENTICATION,
            "Google Docs credentials are unavailable",
            Receipt.empty());
      Exchange response;
      try {
        response = session.send(path, null);
      } catch (IOException unavailable) {
        return retry(FailureKind.TRANSPORT, Duration.ZERO);
      }
      Receipt receipt =
          session.receipt(
              response, response.success() && response.body != null ? input.documentId : "");
      if (response.success()) {
        if (response.body == null)
          return failed(
              "tooLarge",
              FailureKind.RESPONSE_TOO_LARGE,
              "Google Docs response exceeds the byte limit",
              receipt);
        QueryAttempt<GetDocumentTextOutput> result =
            DocumentTextResponse.decode(response.body, format, textLimit, receipt);
        if (session.containsSecret(JSON.valueToTree(result.getValue())))
          return failed(
              "invalidResponse",
              FailureKind.PROTOCOL,
              "Google Docs returned an invalid document",
              receipt);
        return result;
      }
      if (response.retryable()) return retry(response.failureKind(), response.delay);
      return failed(
          response.status == 404 ? "notFound" : "providerRejected",
          response.failureKind(),
          "Google Docs rejected the read",
          receipt);
    }
  }

  DocumentSession openSession(Call call) throws IOException, InterruptedException {
    DocsCredentials keys;
    try {
      keys = Credentials.resolveCredential(credentials, call, refresh);
    } catch (ReauthorizationRequiredException
        | ObjectNotFoundException
        | ConnectionNotSelectedException
        | CredentialBrokerRejectedException
        | IllegalArgumentException terminal) {
      return null;
    }
    return keys != null && keys.canRead() ? new DocumentSession(call, keys) : null;
  }

  final class DocumentSession {
    final Call call;
    final DocsCredentials initial;
    DocsCredentials keys;

    DocumentSession(Call call, DocsCredentials keys) {
      this.call = call;
      this.keys = keys;
      this.initial = keys;
    }

    boolean containsSecret(JsonNode value) {
      return DocsClient.containsSecret(value, keys)
          || initial != keys && DocsClient.containsSecret(value, initial);
    }

    Receipt receipt(Exchange response, String documentId) {
      String object =
          keys.containsSecret(documentId) || initial.containsSecret(documentId) ? "" : documentId;
      return new Receipt(
          call.getId(),
          "google-docs",
          Rfc3339NanoTimestamp.now(),
          call.getIdempotencyKey(),
          object,
          response.requestId,
          Collections.emptyMap());
    }

    Exchange send(String path, byte[] payload) throws IOException, InterruptedException {
      return sendWithRefresh(endpoint + path, payload, "application/json; charset=UTF-8", null);
    }

    Exchange readDrive(String path, Instant attemptEnd) throws IOException, InterruptedException {
      Duration remaining = Duration.between(Instant.now(), attemptEnd);
      long reserveMillis = Math.max(1, Math.min(1000, remaining.toMillis() / 10));
      return sendWithRefresh(
          driveEndpoint + path, null, null, attemptEnd.minusMillis(reserveMillis));
    }

    Exchange createDriveFile(DriveCreateRequest upload, Instant deadline)
        throws IOException, InterruptedException {
      Duration remaining = Duration.between(Instant.now(), deadline);
      if (remaining.isNegative() || remaining.isZero())
        throw new ProviderTransportException(true, null, ProviderHttpHeaders.EMPTY);
      return sendOnce(driveEndpoint + upload.path, upload.body, upload.contentType, remaining);
    }

    private Exchange sendWithRefresh(String url, byte[] payload, String type, Instant deadline)
        throws IOException, InterruptedException {
      Exchange first = sendOnce(url, payload, type, timeout(deadline));
      if (first.status != 401 || !(credentials instanceof RejectedCredentialRefreshingProvider))
        return first;
      try {
        if (!refreshRejectedCredential()) return first;
      } catch (IOException | RuntimeException unavailable) {
        return first;
      }
      return sendOnce(url, payload, type, timeout(deadline));
    }

    private Duration timeout(Instant deadline) throws IOException {
      if (deadline == null) return null;
      Duration remaining = Duration.between(Instant.now(), deadline);
      if (remaining.isNegative() || remaining.isZero())
        throw new ProviderTransportException(true, null, ProviderHttpHeaders.EMPTY);
      return remaining.compareTo(Duration.ofSeconds(25)) > 0 ? Duration.ofSeconds(25) : remaining;
    }

    boolean refreshRejectedCredential() throws IOException, InterruptedException {
      if (!(credentials instanceof RejectedCredentialRefreshingProvider)) return false;
      DocsCredentials fresh =
          Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
      if (fresh == null || !fresh.canRead()) return false;
      keys = fresh;
      return true;
    }

    private Exchange sendOnce(String url, byte[] payload, String contentType, Duration timeout)
        throws IOException, InterruptedException {
      ProviderHttpRequest.Builder request =
          ProviderHttpRequest.newBuilder(payload == null ? "GET" : "POST", url)
              .header("Authorization", "Bearer " + keys.accessToken.reveal())
              .timeout(timeout);
      if (payload != null) request.header("Content-Type", contentType).body(payload);
      try (ProviderHttpResponse response = transport.send(request.build())) {
        int status = response.getStatusCode();
        ProviderHttpHeaders headers = response.getHeaders();
        String requestId = headers.first("X-Goog-Request-Id");
        if (requestId == null || requestId.isEmpty()) requestId = headers.first("X-Request-Id");
        if (requestId == null
            || keys.containsSecret(requestId)
            || initial.containsSecret(requestId)) requestId = "";
        byte[] body;
        try {
          body =
              response.readBoundedBody(
                  status >= 200 && status < 300 ? limit : ProviderHttp.MAX_ERROR_BODY_BYTES);
        } catch (BodyTooLargeException large) {
          body = null;
        } catch (IOException unreadable) {
          throw new ProviderTransportException(false, status, headers);
        }
        return new Exchange(
            status,
            body,
            requestId,
            ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now()));
      } catch (AddressRefusalException refused) {
        throw new ProviderTransportException(true, null, ProviderHttpHeaders.EMPTY);
      }
    }
  }

  static final class Exchange {
    final int status;
    final byte[] body;
    final String requestId;
    final Duration delay;

    Exchange(int status, byte[] body, String requestId, Duration delay) {
      this.status = status;
      this.body = body;
      this.requestId = requestId;
      this.delay = delay;
    }

    boolean success() {
      return status >= 200 && status < 300;
    }

    boolean retryable() {
      return failureKind() == FailureKind.RATE_LIMIT || status == 408 || status >= 500;
    }

    FailureKind failureKind() {
      switch (status) {
        case 401:
          return FailureKind.AUTHENTICATION;
        case 403:
          return quotaReason(body) ? FailureKind.RATE_LIMIT : FailureKind.AUTHORIZATION;
        case 404:
          return FailureKind.NOT_FOUND;
        case 409:
          return FailureKind.CONFLICT;
        case 429:
          return FailureKind.RATE_LIMIT;
        default:
          return status >= 500 || status == 408
              ? FailureKind.AVAILABILITY
              : FailureKind.PROVIDER_REJECTION;
      }
    }
  }

  private static boolean containsSecret(JsonNode node, DocsCredentials keys) {
    if (node.isTextual()) return keys.containsSecret(node.textValue());
    for (Iterator<String> names = node.fieldNames(); names.hasNext(); )
      if (keys.containsSecret(names.next())) return true;
    for (JsonNode child : node) if (containsSecret(child, keys)) return true;
    return false;
  }

  private static boolean quotaReason(byte[] body) {
    if (body == null) return false;
    try {
      JsonNode value = JSON.readTree(body);
      if (value == null) return false;
      for (String pointer :
          Arrays.asList("/error/status", "/error/details/0/reason", "/error/errors/0/reason")) {
        String reason = value.at(pointer).asText("");
        if (Arrays.asList("RATE_LIMIT_EXCEEDED", "rateLimitExceeded", "userRateLimitExceeded")
            .contains(reason)) return true;
      }
    } catch (IOException ignored) {
      /* A malformed error body leaves HTTP status as the only classification. */
    }
    return false;
  }
}
