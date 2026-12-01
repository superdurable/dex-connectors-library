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
  private final String endpoint;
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
    String endpoint = ORIGIN;
    long limit = 0;
    int size = 0;
    Iterator<Map.Entry<String, JsonNode>> fields = config.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "driveEndpoint":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Drive endpoint");
          if (!value.textValue().isEmpty()) ProviderHttp.validateBaseUrl(value.textValue());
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
        endpoint.regionMatches(true, 0, "http://", 0, 7)
            ? AddressPolicy.PRIVATE_NETWORK_HTTP
            : AddressPolicy.PUBLIC_HTTPS;
    return new DocsClient(
        endpoint,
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

  private static String escape(String value) {
    try {
      return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
    } catch (UnsupportedEncodingException impossible) {
      throw new AssertionError(impossible);
    }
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
      DocsCredentials keys;
      try {
        keys = Credentials.resolveCredential(credentials, call, refresh);
      } catch (ReauthorizationRequiredException
          | ObjectNotFoundException
          | ConnectionNotSelectedException
          | CredentialBrokerRejectedException
          | IllegalArgumentException terminal) {
        keys = null;
      } catch (IOException | RuntimeException unavailable) {
        return retry(FailureKind.AUTHENTICATION, Duration.ZERO);
      }
      if (keys == null || !keys.canRead())
        return failed(
            "defect",
            FailureKind.AUTHENTICATION,
            "Google Docs credentials are unavailable",
            Receipt.empty());
      DocsCredentials initial = keys;
      for (int i = 0; i < 2; i++) {
        ProviderHttpRequest request =
            ProviderHttpRequest.newBuilder("GET", endpoint + path)
                .header("Authorization", "Bearer " + keys.accessToken.reveal())
                .build();
        int status;
        byte[] body;
        Duration delay;
        String requestId;
        try (ProviderHttpResponse response = transport.send(request)) {
          status = response.getStatusCode();
          requestId = response.getHeaders().first("X-Goog-Request-Id");
          if (requestId == null || requestId.isEmpty())
            requestId = response.getHeaders().first("X-Request-Id");
          if (requestId == null
              || (keys.containsSecret(requestId) || initial.containsSecret(requestId)))
            requestId = "";
          delay =
              ProviderHttp.parseRetryAfter(
                  response.getHeaders().first("Retry-After"), Instant.now());
          try {
            body = response.readBoundedBody(Math.max(limit, ProviderHttp.MAX_ERROR_BODY_BYTES));
          } catch (BodyTooLargeException tooLarge) {
            body = null;
          }
        } catch (IOException unavailable) {
          return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
        boolean success = status >= 200 && status < 300;
        String object =
            success
                    && body != null
                    && body.length <= limit
                    && !keys.containsSecret(input.documentId)
                    && !initial.containsSecret(input.documentId)
                ? input.documentId
                : "";
        Receipt receipt =
            new Receipt(
                call.getId(),
                "google-docs",
                Rfc3339NanoTimestamp.now(),
                call.getIdempotencyKey(),
                object,
                requestId,
                Collections.emptyMap());
        if (success) {
          if (body == null || body.length > limit)
            return failed(
                "tooLarge",
                FailureKind.RESPONSE_TOO_LARGE,
                "Google Docs response exceeds the byte limit",
                receipt);
          QueryAttempt<GetDocumentTextOutput> result =
              DocumentTextResponse.decode(body, format, textLimit, receipt);
          JsonNode rendered = JSON.valueToTree(result.getValue());
          if (containsSecret(rendered, keys)
              || (keys != initial && containsSecret(rendered, initial)))
            return failed(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google Docs returned an invalid document",
                receipt);
          return result;
        }
        if (status == 401
            && i == 0
            && credentials instanceof RejectedCredentialRefreshingProvider) {
          try {
            DocsCredentials fresh =
                Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
            if (fresh != null && fresh.canRead()) {
              keys = fresh;
              continue;
            }
          } catch (IOException | RuntimeException ignored) {
            /* Preserve the original 401 if renewal cannot supply a token. */
          }
        }
        boolean quota = status == 429 || status == 403 && quotaReason(body);
        if (quota || status == 408 || status >= 500)
          return retry(quota ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
        FailureKind kind =
            status == 401
                ? FailureKind.AUTHENTICATION
                : status == 403
                    ? FailureKind.AUTHORIZATION
                    : status == 404
                        ? FailureKind.NOT_FOUND
                        : status == 409 ? FailureKind.CONFLICT : FailureKind.PROVIDER_REJECTION;
        return failed(
            status == 404 ? "notFound" : "providerRejected",
            kind,
            "Google Docs rejected the read",
            receipt);
      }
      throw new IllegalStateException("Google Docs refresh exceeded one retry");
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
