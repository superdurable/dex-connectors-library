// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** Client and credential source for bounded Microsoft Graph To Do reads. */
public final class TodoClient {
  static final String CONNECTOR = "microsoft-todo";
  static final String PROVIDER = "microsoft";
  static final String ORIGIN = "https://graph.microsoft.com";
  static final String VERSION_PATH = "/v1.0";
  static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
  private static final JsonNode AUTH = resource("refresh-authorization.json");
  private static final int MAX_PAGES = 20;
  private static final int MAX_ITEMS = 2000;
  private final long responseLimit;
  private final CredentialProvider<TodoCredentials> credentials;
  private final ProviderHttpTransport requests;
  private final ManifestCredentialRefreshDriver<TodoCredentials> refresh;

  /** Construct a client using Graph and token transports. Zero response limit uses the manifest default. */
  public TodoClient(long maxResponseBytes, CredentialProvider<TodoCredentials> credentials,
      ProviderHttpTransport requests, ProviderHttpTransport tokens) {
    if (maxResponseBytes < 0) throw new IllegalArgumentException("Microsoft To Do response limit must be positive");
    this.responseLimit = maxResponseBytes == 0 ? 1 << 20 : maxResponseBytes;
    this.credentials = Objects.requireNonNull(credentials);
    this.requests = Objects.requireNonNull(requests);
    this.refresh = new ManifestCredentialRefreshDriver<>("Microsoft", AUTH, TodoCredentials.ACCESSOR,
        Objects.requireNonNull(tokens), Collections.emptyMap(), Instant::now);
  }

  /** Bind a named project connection and its managed OAuth refresh credentials. */
  public static TodoClient fromProject(LoadedProject project, String name) {
    ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
        .filter(c -> CONNECTOR.equals(c.getConnectorId()) && name.equals(c.getConnectionName()))
        .findFirst().orElseThrow(() -> new IllegalArgumentException("Microsoft To Do connection is missing"));
    String method = connection.getAuthMethodId();
    if (!PROVIDER.equals(connection.getProvider()) || !(method == null || method.isEmpty() || "oauth2".equals(method)))
      throw new IllegalArgumentException("Microsoft To Do connection identity differs");
    long limit = 0;
    Iterator<Map.Entry<String, JsonNode>> fields = connection.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      if (!"maxResponseBytes".equals(field.getKey()))
        throw new IllegalArgumentException("Unexpected Microsoft To Do configuration field");
      JsonNode value = field.getValue();
      if (value.isNull() || value.isTextual() && value.textValue().isEmpty()) continue;
      if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
        throw new IllegalArgumentException("Invalid Microsoft To Do response limit");
      limit = value.longValue();
    }
    CredentialProvider<TodoCredentials> provider = new RefreshingProjectCredentialProvider<>(
        project.getConnections(), new ConnectionKey(CONNECTOR, name),
        value -> TodoCredentials.fromMaterial(value, false), TodoCredentials::toMaterial,
        value -> TodoCredentials.fromMaterial(value, true));
    return new TodoClient(limit, provider,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        new ProviderHttpClient(Duration.ofSeconds(8), AddressPolicy.PUBLIC_HTTPS));
  }

  /** Bind the account's list collection Query. */
  public Query<ListTaskListsInput, TaskListsPage> listTaskLists() { return TodoQueries.listTaskLists(this); }

  /** Bind the list's task collection Query. */
  public Query<ListTasksInput, TasksPage> listTasks() { return TodoQueries.listTasks(this); }

  /** Bind the Query for a single To Do list. */
  public Query<GetTaskListInput, TaskList> getTaskList() { return TodoQueries.getTaskList(this); }

  /** Bind the Query for a single To Do task. */
  public Query<GetTaskInput, Task> getTask() { return TodoQueries.getTask(this); }

  /** Bind the linked-resource collection Query. */
  public Query<ListLinkedResourcesInput, LinkedResourcesPage> listLinkedResources() {
    return TodoQueries.listLinkedResources(this);
  }

  /** Bind the Query for one linked resource. */
  public Query<GetLinkedResourceInput, LinkedResource> getLinkedResource() {
    return TodoQueries.getLinkedResource(this);
  }

  JsonNode readOne(Call call, String path) throws ReadFailure, InterruptedException {
    return read(credential(call), ORIGIN + VERSION_PATH + path);
  }

  List<JsonNode> readCollection(Call call, String path) throws ReadFailure, InterruptedException {
    TodoCredentials credential = credential(call);
    String requestedPath = VERSION_PATH + path;
    String target = ORIGIN + requestedPath;
    Set<String> seen = new HashSet<>();
    List<JsonNode> records = new ArrayList<>();
    for (int page = 0; page < MAX_PAGES; page++) {
      if (!seen.add(target)) throw ReadFailure.malformed();
      JsonNode response = read(credential, target);
      JsonNode entries = response.path("value");
      if (!entries.isArray()) throw ReadFailure.malformed();
      if (records.size() + entries.size() > MAX_ITEMS) throw ReadFailure.tooLarge();
      entries.forEach(records::add);
      JsonNode next = response.path("@odata.nextLink");
      if (next.isMissingNode() || next.isNull() || next.isTextual() && next.textValue().isEmpty()) return records;
      if (!next.isTextual()) throw ReadFailure.malformed();
      target = next.textValue();
      try {
        URI url = URI.create(target);
        if (!target.startsWith(ORIGIN + "/") || !"graph.microsoft.com".equals(url.getRawAuthority())
            || url.getRawFragment() != null || !requestedPath.equals(url.getRawPath()))
          throw ReadFailure.malformed();
      } catch (IllegalArgumentException invalid) {
        throw ReadFailure.malformed();
      }
    }
    throw ReadFailure.tooLarge();
  }

  private TodoCredentials credential(Call call) throws ReadFailure, InterruptedException {
    TodoCredentials material;
    try {
      material = Credentials.resolveCredential(credentials, call, refresh);
    } catch (ReauthorizationRequiredException terminal) {
      throw ReadFailure.auth();
    } catch (IOException | RuntimeException unavailable) {
      throw ReadFailure.transport();
    }
    if (material == null || !ProviderHttp.isHeaderSafeCredential(material.accessToken.reveal()))
      throw ReadFailure.auth();
    return material;
  }

  private JsonNode read(TodoCredentials credential, String target) throws ReadFailure, InterruptedException {
    ProviderHttpRequest request = ProviderHttpRequest.newBuilder("GET", target)
        .header("Authorization", "Bearer " + credential.accessToken.reveal())
        .header("Accept", "application/json").build();
    try (ProviderHttpResponse response = requests.send(request)) {
      int status = response.getStatusCode();
      if (status == 408 || status == 429 || status >= 500)
        throw new ReadFailure("", FailureKind.AVAILABILITY,
            ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now()));
      if (status == 404) throw new ReadFailure("notFound", FailureKind.NOT_FOUND);
      if (status != 200) throw new ReadFailure("providerRejected", FailureKind.PROVIDER_REJECTION);
      byte[] body = response.readBoundedBody(responseLimit);
      JsonNode document;
      try {
        document = JSON.readTree(body);
      } catch (IOException malformed) {
        throw ReadFailure.malformed();
      }
      if (document == null || !document.isObject() || reflects(document, credential))
        throw ReadFailure.malformed();
      return document;
    } catch (BodyTooLargeException large) {
      throw ReadFailure.tooLarge();
    } catch (IOException unavailable) {
      throw ReadFailure.transport();
    }
  }

  private static boolean reflects(JsonNode document, TodoCredentials credential) {
    Deque<JsonNode> pending = new ArrayDeque<>();
    pending.push(document);
    while (!pending.isEmpty()) {
      JsonNode node = pending.pop();
      if (node.isTextual() && credential.reflects(node.textValue())) return true;
      if (node.isObject()) {
        Iterator<String> names = node.fieldNames();
        while (names.hasNext()) if (credential.reflects(names.next())) return true;
      }
      if (node.isContainerNode()) node.forEach(pending::push);
    }
    return false;
  }

  static QueryDefinition definition(String operation) {
    try {
      QueryDefinition definition = JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
      definition.validate();
      return definition;
    } catch (IOException invalid) {
      throw new IllegalStateException("Invalid Microsoft To Do operation definition", invalid);
    }
  }

  private static JsonNode resource(String name) {
    try (InputStream stream = TodoClient.class.getResourceAsStream("/META-INF/dex-connectors/microsoft/todo/" + name)) {
      return JSON.readTree(Objects.requireNonNull(stream));
    } catch (IOException invalid) {
      throw new IllegalStateException("Invalid Microsoft To Do package metadata", invalid);
    }
  }

  static final class ReadFailure extends Exception {
    private static final long serialVersionUID = 1L;
    final String branch;
    final FailureKind kind;
    final Duration delay;

    ReadFailure(String branch, FailureKind kind) { this(branch, kind, Duration.ZERO); }

    ReadFailure(String branch, FailureKind kind, Duration delay) {
      this.branch = branch;
      this.kind = kind;
      this.delay = delay;
    }

    static ReadFailure invalidInput() { return new ReadFailure("defect", FailureKind.VALIDATION); }
    static ReadFailure malformed() { return new ReadFailure("invalidResponse", FailureKind.PROTOCOL); }
    static ReadFailure tooLarge() { return new ReadFailure("invalidResponse", FailureKind.RESPONSE_TOO_LARGE); }
    static ReadFailure auth() { return new ReadFailure("defect", FailureKind.AUTHENTICATION); }
    static ReadFailure transport() { return new ReadFailure("", FailureKind.TRANSPORT); }
  }
}
