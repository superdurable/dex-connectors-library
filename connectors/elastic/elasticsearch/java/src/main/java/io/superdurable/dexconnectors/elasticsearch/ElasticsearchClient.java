// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/**
 * Elasticsearch project binding shared by all operations. Credentials are resolved on each
 * dispatch.
 */
public final class ElasticsearchClient {
  static final ObjectMapper JSON =
      new ObjectMapper()
          .enable(
              DeserializationFeature.FAIL_ON_TRAILING_TOKENS,
              DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
  private static final JsonNode DEFINITIONS = definitions();
  final Config config;
  private final CredentialProvider<Credentials> credentials;
  private final ProviderHttpTransport transport;

  /** Cluster endpoint and HTTP bounds for one project connection. */
  public static final class Config {
    final String clusterUrl;
    final Duration timeout;
    final long maxResponseBytes, maxDocumentBytes;

    /** Use the manifest defaults at the selected cluster endpoint. */
    public Config(String clusterUrl) {
      this(clusterUrl, Duration.ZERO, 0, 0);
    }

    /** Set request timeout and byte limits. Zero selects the manifest default for each limit. */
    public Config(
        String clusterUrl, Duration timeout, long maxResponseBytes, long maxDocumentBytes) {
      this.clusterUrl = ProviderHttp.validateBaseUrl(clusterUrl);
      if (Objects.requireNonNull(timeout).isNegative()
          || maxResponseBytes < 0
          || maxDocumentBytes < 0)
        throw new IllegalArgumentException("Invalid Elasticsearch HTTP bounds");
      this.timeout = timeout.isZero() ? Duration.ofSeconds(15) : timeout;
      this.maxResponseBytes = maxResponseBytes == 0 ? 4194304 : maxResponseBytes;
      this.maxDocumentBytes = maxDocumentBytes == 0 ? 1048576 : maxDocumentBytes;
    }
  }

  /** Internal user and password used only to authorize the current request. */
  public static final class Credentials {
    private final String username;
    private final SecretString secret;

    /** Bind the Elasticsearch user's username and secret. */
    public Credentials(String username, SecretString secret) {
      this.username = Objects.requireNonNull(username);
      this.secret = Objects.requireNonNull(secret);
    }

    private String authorization() {
      String user = username, password = secret.reveal();
      if (user.isEmpty()
          || password.isEmpty()
          || !ElasticsearchWire.validText(user)
          || user.indexOf(':') >= 0
          || ElasticsearchWire.hasControlDelimiter(user)
          || !ProviderHttp.isHeaderSafeCredential(password))
        throw new IllegalArgumentException("Invalid Elasticsearch user");
      return "Basic "
          + Base64.getEncoder()
              .encodeToString((user + ":" + password).getBytes(StandardCharsets.UTF_8));
    }
  }

  /** Bind settings and per-call credentials using the SDK HTTP transport. */
  public ElasticsearchClient(Config config, CredentialProvider<Credentials> credentials) {
    this(config, credentials, defaultTransport(config));
  }

  /** Bind settings, per-call credentials, and a caller-supplied transport. */
  public ElasticsearchClient(
      Config config, CredentialProvider<Credentials> credentials, ProviderHttpTransport transport) {
    this.config = Objects.requireNonNull(config);
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
  }

  private static ProviderHttpTransport defaultTransport(Config config) {
    ProviderHttpClient publicClient =
        new ProviderHttpClient(config.timeout, AddressPolicy.PUBLIC_HTTPS);
    ProviderHttpClient localClient =
        new ProviderHttpClient(config.timeout, AddressPolicy.PRIVATE_NETWORK_HTTP);
    return request ->
        (request.getUrl().startsWith("http://") ? localClient : publicClient).send(request);
  }

  /** Load the named project's ordinary settings and resolve private material at call time. */
  public static ElasticsearchClient fromProject(LoadedProject project, String name) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                c ->
                    "elasticsearch".equals(c.getConnectorId())
                        && name.equals(c.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Elasticsearch connection missing"));
    if (!"elasticsearch".equals(selected.getProvider()))
      throw new IllegalArgumentException("Unexpected Elasticsearch provider");
    JsonNode settings = selected.getConfiguration();
    Set<String> known =
        new HashSet<>(
            Arrays.asList("clusterUrl", "maxDocumentBytes", "timeout", "maxResponseBytes"));
    settings
        .fieldNames()
        .forEachRemaining(
            field -> {
              if (!known.contains(field))
                throw new IllegalArgumentException("Unknown Elasticsearch setting");
            });
    Config config =
        new Config(
            setting(settings, "clusterUrl"),
            Duration.ofNanos(number(settings, "timeout")),
            number(settings, "maxResponseBytes"),
            number(settings, "maxDocumentBytes"));
    ProjectCredentialProvider<Credentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("elasticsearch", name),
            material -> {
              if (material.size() != 2
                  || !material.path("username").isTextual()
                  || !material.path("password").isTextual())
                throw new IllegalArgumentException("Invalid Elasticsearch user");
              return new Credentials(
                  material.get("username").textValue(),
                  new SecretString(material.get("password").textValue()));
            },
            null);
    return new ElasticsearchClient(config, provider);
  }

  private static long number(JsonNode settings, String key) {
    JsonNode value = settings.get(key);
    if (value == null || (value.isTextual() && value.textValue().isEmpty())) return 0;
    if (!value.isIntegralNumber() || !value.canConvertToLong())
      throw new IllegalArgumentException("Invalid Elasticsearch " + key);
    return value.longValue();
  }

  private static String setting(JsonNode settings, String key) {
    JsonNode value = settings.get(key);
    if (value == null) return "";
    if (!value.isTextual()) throw new IllegalArgumentException("Invalid Elasticsearch " + key);
    return value.textValue();
  }

  /** Bind the UpdateDocument operation to this connection. */
  public Mutation<UpdateDocumentInput, IndexedDocument> updateDocument() {
    return new UpdateDocumentOperation(this);
  }

  /** Bind the CreateDocument operation to this connection. */
  public Mutation<CreateDocumentInput, IndexedDocument> createDocument() {
    return new CreateDocumentOperation(this);
  }

  /** Bind the IndexDocument operation to this connection. */
  public Mutation<IndexDocumentInput, IndexedDocument> indexDocument() {
    return new IndexDocumentOperation(this);
  }

  /** Bind the CreateIndex operation to this connection. */
  public Mutation<IndexNameInput, IndexResult> createIndex() {
    return new CreateIndexOperation(this);
  }

  /** Bind the DeleteIndex operation to this connection. */
  public Mutation<IndexNameInput, IndexResult> deleteIndex() {
    return new DeleteIndexOperation(this);
  }

  /** Bind the DeleteDocument operation to this connection. */
  public Mutation<DeleteDocumentInput, DeletedDocument> deleteDocument() {
    return new DeleteDocumentOperation(this);
  }

  /** Bind the GetIndex operation to this connection. */
  public Query<IndexNameInput, IndexDetails> getIndex() {
    return new GetIndexOperation(this);
  }

  /** Bind the ListIndices operation to this connection. */
  public Query<ListIndicesInput, IndexList> listIndices() {
    return new ListIndicesOperation(this);
  }

  /** Bind the GetDocument operation to this connection. */
  public Query<GetDocumentInput, RetrievedDocument> getDocument() {
    return new GetDocumentOperation(this);
  }

  /** Bind the SearchDocuments operation to this connection. */
  public Query<SearchDocumentsInput, SearchPage> searchDocuments() {
    return new SearchDocumentsOperation(this);
  }

  static <T> T definition(String operation, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(operation), type);
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Elasticsearch operation metadata", e);
    }
  }

  private static JsonNode definitions() {
    try (InputStream stream =
        ElasticsearchClient.class.getResourceAsStream(
            "/META-INF/dex-connectors/elastic/elasticsearch/operation-definitions.json")) {
      return JSON.readTree(Objects.requireNonNull(stream));
    } catch (IOException e) {
      throw new IllegalStateException("Missing Elasticsearch resource", e);
    }
  }

  enum RequestKind {
    DOCUMENT,
    SEARCH,
    INDEX
  }

  ElasticsearchWire.Response send(
      Call call, String method, String address, byte[] body, RequestKind kind)
      throws DispatchFailure, InterruptedException {
    return send(call, method, address, body, kind, null);
  }

  ElasticsearchWire.Response send(
      Call call,
      String method,
      String address,
      byte[] body,
      RequestKind kind,
      Duration writeTimeout)
      throws DispatchFailure, InterruptedException {
    boolean search = kind == RequestKind.SEARCH;
    Credentials material;
    try {
      material = credentials.resolve(call);
    } catch (ReauthorizationRequiredException
        | ObjectNotFoundException
        | ConnectionNotSelectedException
        | CredentialBrokerRejectedException terminal) {
      throw invalidCredentials();
    } catch (IOException | RuntimeException error) {
      String message = error.getMessage();
      if (credentials instanceof ProjectCredentialProvider
          && error instanceof IllegalArgumentException
          && ("project credential decoding failed".equals(message)
              || "shared project credential decoding failed".equals(message)
              || "expired project credential requires refresh".equals(message)))
        throw invalidCredentials();
      throw new DispatchFailure(
          FailureKind.AVAILABILITY, "Elasticsearch credentials are temporarily unavailable");
    }
    if (material == null) throw invalidCredentials();
    String authorization;
    try {
      authorization = material.authorization();
    } catch (IllegalArgumentException invalid) {
      throw invalidCredentials();
    }
    ProviderHttpRequest.Builder builder =
        ProviderHttpRequest.newBuilder(method, address)
            .header("Authorization", authorization)
            .header("Accept", "application/json");
    if (writeTimeout != null)
      builder.timeout(writeTimeout.compareTo(config.timeout) < 0 ? writeTimeout : config.timeout);
    if (body != null) builder.header("Content-Type", "application/json");
    if (body != null) builder.body(body);
    ProviderHttpResponse response;
    try {
      response = transport.send(builder.build());
    } catch (IOException e) {
      throw new DispatchFailure(
          search ? FailureKind.AVAILABILITY : FailureKind.TRANSPORT,
          "Elasticsearch request failed");
    }
    try (ProviderHttpResponse received = response) {
      int status = received.getStatusCode();
      if (status == 408
          || (status == 409 && kind != RequestKind.INDEX)
          || status == 429
          || status >= 500)
        throw new DispatchFailure(
            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
            "Elasticsearch is temporarily unavailable",
            ProviderHttp.parseRetryAfter(received.getHeaders().first("Retry-After"), Instant.now()),
            null,
            status == 429 || status == 503);
      if (search && status != 200)
        throw status == 404 ? DispatchFailure.missingIndex() : DispatchFailure.rejected(status);
      byte[] bytes = received.readBoundedBody(config.maxResponseBytes);
      JsonNode json = null;
      try {
        json = JSON.readTree(bytes);
      } catch (IOException malformed) {
        return new ElasticsearchWire.Response(
            status, com.fasterxml.jackson.databind.node.NullNode.instance);
      }
      return new ElasticsearchWire.Response(
          status, json == null ? com.fasterxml.jackson.databind.node.NullNode.instance : json);
    } catch (DispatchFailure issue) {
      throw issue;
    } catch (BodyTooLargeException tooLarge) {
      throw new DispatchFailure(
          FailureKind.RESPONSE_TOO_LARGE,
          "Elasticsearch response exceeded its limit",
          Duration.ZERO,
          search ? "invalidResponse" : null);
    } catch (IOException interrupted) {
      throw new DispatchFailure(
          search ? FailureKind.AVAILABILITY : FailureKind.TRANSPORT,
          "Elasticsearch response was interrupted");
    }
  }

  private static DispatchFailure invalidCredentials() {
    return new DispatchFailure(
        FailureKind.AUTHENTICATION,
        "Elasticsearch credentials are unavailable or invalid",
        Duration.ZERO,
        "defect");
  }
}
