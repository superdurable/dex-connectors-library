// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Connection and per-attempt credentials for Todoist task operations. */
public final class TodoistClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://api.todoist.com/api/v1";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  private final CredentialProvider<TodoistCredentials> credentials;
  private final ProviderHttpTransport transport;
  private final long byteLimit;
  private final String origin;
  private final Duration requestTimeout;

  /** Bind the default provider endpoint and resolve credentials for each read. */
  public TodoistClient(CredentialProvider<TodoistCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        1048576);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public TodoistClient(
      String baseUrl,
      CredentialProvider<TodoistCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(baseUrl, credentials, transport, maxResponseBytes, Duration.ofSeconds(15));
  }

  private TodoistClient(
      String baseUrl,
      CredentialProvider<TodoistCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Duration timeout) {
    this.requestTimeout = timeout;
    this.origin =
        ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_ORIGIN : baseUrl)
            .replaceAll("/+$", "");
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Todoist response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static TodoistClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static TodoistClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(entry ->
                "todoist".equals(entry.getConnectorId())
                    && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Todoist connection is missing"));
    if (!"todoist".equals(selected.getProvider()))
      throw new IllegalArgumentException("Todoist connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 15000000000L;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Todoist origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Todoist timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Todoist response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Todoist configuration field");
      }
    }
    ProjectCredentialProvider<TodoistCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("todoist", connectionName),
            material -> {
              if (material.size() != 1 || !material.path("api_token").isTextual())
                throw new IllegalArgumentException("Invalid Todoist credential fields");
              return new TodoistCredentials(
                  new SecretString(material.get("api_token").textValue()));
            },
            null);
    return new TodoistClient(
        baseUrl,
        provider,
        transport == null
            ? new ProviderHttpClient(
                Duration.ofNanos(timeout),
                baseUrl.startsWith("http://")
                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                    : AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit,
        Duration.ofNanos(timeout));
  }

  /** Read one task by its immutable ID. */
  public Query<GetTaskInput, Task> getTask() {
    return new TaskQuery<>(
        this,
        "getTask",
        i -> TaskPages.taskPath(i.taskId),
        (i, wire) -> TaskPages.task(wire, i.taskId),
        Task::empty);
  }

  /** List one page of tasks. */
  public Query<ListTasksInput, TaskPage> listTasks() {
    return new TaskQuery<>(
        this, "listTasks", TaskPages::pagePath, TaskPages::page, TaskPage::empty);
  }

  /** Delete a task and its subtasks by immutable ID. */
  public Mutation<DeleteTaskInput, DeleteTaskOutcome> deleteTask() {
    return new DeleteTaskOperation(this);
  }

  /** Close the selected task by immutable ID. */
  public Mutation<CloseTaskInput, ClosedTask> closeTask() {
    return new CloseTaskOperation(this);
  }

  /** Reopen the selected task by immutable ID. */
  public Mutation<ReopenTaskInput, ReopenedTask> reopenTask() {
    return new ReopenTaskOperation(this);
  }

  /** Replace specified task fields and confirm an ambiguous success by reading the task. */
  public Mutation<UpdateTaskContentInput, Task> updateTaskContent() {
    return new UpdateTaskContentOperation(this);
  }

  /** Create a task with bounded resend and read-back by its accepted ID. */
  public Mutation<CreateTaskInput, Task> createTask() {
    return new CreateTaskOperation(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Todoist operation definition", error);
    }
  }

  String token(Call call) throws CredentialFailure, CredentialUnavailable, InterruptedException {
    final TodoistCredentials keys;
    try {
      keys = credentials.resolve(call);
    } catch (ObjectNotFoundException
        | CredentialBrokerRejectedException
        | ConnectionNotSelectedException
        | ReauthorizationRequiredException invalid) {
      throw new CredentialFailure();
    } catch (IOException | RuntimeException unavailable) {
      throw new CredentialUnavailable();
    }
    if (keys == null) throw new CredentialFailure();
    String token = keys.apiToken.reveal();
    if (token.isEmpty() || !ProviderHttp.isHeaderSafeCredential(token))
      throw new CredentialFailure();
    return token;
  }

  ProviderHttpResponse send(String method, String path, String token, long deadline)
      throws IOException {
    return send(method, path, token, deadline, null, null);
  }

  ProviderHttpResponse send(
      String method, String path, String token, long deadline, String contentType, byte[] body)
      throws IOException {
    return send(method, path, token, deadline, contentType, body, null);
  }

  ProviderHttpResponse send(
      String method,
      String path,
      String token,
      long deadline,
      String contentType,
      byte[] body,
      String requestId)
      throws IOException {
    Duration remaining = Duration.ofNanos(deadline - System.nanoTime());
    if (remaining.compareTo(Duration.ofSeconds(3)) < 0) throw new AttemptExpired();
    Duration timeout = remaining.compareTo(requestTimeout) < 0 ? remaining : requestTimeout;
    ProviderHttpRequest.Builder request =
        ProviderHttpRequest.newBuilder(method, origin + path)
            .timeout(timeout)
            .header("Accept", "application/json")
            .header("Authorization", "Bearer " + token);
    if (requestId != null) request.header("X-Request-Id", requestId);
    if (contentType != null) request.header("Content-Type", contentType);
    if (body != null) request.body(body);
    return transport.send(request.build());
  }

  static final class CredentialFailure extends IOException {}

  static final class CredentialUnavailable extends IOException {}

  static final class AttemptExpired extends IOException {}

  long byteLimit() {
    return byteLimit;
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        TodoistClient.class.getResourceAsStream("/META-INF/dex-connectors/doist/todoist/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Todoist resource", e);
    }
  }
}
