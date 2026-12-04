// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Connection and per-attempt credentials for Airtable record operations. */
public final class AirtableClient {
  static final ObjectMapper JSON =
      new ObjectMapper()
          .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
          .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://api.airtable.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  private final CredentialProvider<AirtableCredentials> credentials;
  private final ProviderHttpTransport transport;
  private final long byteLimit;
  private final String origin;
  final int pollPageSize;
  final Duration pollInterval;
  final AirtablePollQuota pollQuota = new AirtablePollQuota();
  private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(25);

  /** Bind the default provider endpoint and resolve credentials for each read. */
  public AirtableClient(CredentialProvider<AirtableCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(25), AddressPolicy.PUBLIC_HTTPS),
        4194304);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public AirtableClient(
      String baseUrl,
      CredentialProvider<AirtableCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(baseUrl, credentials, transport, maxResponseBytes, Duration.ofSeconds(30), 100);
  }

  private AirtableClient(
      String baseUrl,
      CredentialProvider<AirtableCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Duration pollInterval,
      int pollPageSize) {
    this.pollInterval = pollInterval;
    this.pollPageSize = pollPageSize;
    this.origin =
        ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_ORIGIN : baseUrl)
            .replaceAll("/+$", "");
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Airtable response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static AirtableClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static AirtableClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "airtable".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Airtable connection is missing"));
    if (!"airtable".equals(selected.getProvider()))
      throw new IllegalArgumentException("Airtable connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    Duration interval = Duration.ofSeconds(30);
    int pageSize = 100;
    long limit = 4194304;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "endpoint":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Airtable origin");
          baseUrl = value.textValue();
          break;
        case "pollInterval":
        case "pollPageSize":
          if (!value.canConvertToLong()
              || !value.isIntegralNumber()
              || value.longValue() < 0
              || (field.getKey().equals("pollPageSize") && value.longValue() > 100)
              || (field.getKey().equals("pollInterval")
                  && value.longValue() != 0
                  && value.longValue() < 1000000000L))
            throw new IllegalArgumentException("Invalid Airtable polling setting");

          if (value.longValue() != 0) {
            if (field.getKey().equals("pollInterval"))
              interval = Duration.ofNanos(value.longValue());
            else pageSize = value.intValue();
          }
          break;
        case "maxResponseBytes":
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Airtable response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Airtable configuration field");
      }
    }
    ProjectCredentialProvider<AirtableCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("airtable", connectionName),
            material -> {
              if (material.size() != 1 || !material.path("personal_access_token").isTextual())
                throw new IllegalArgumentException("Invalid Airtable credential fields");
              return new AirtableCredentials(
                  new SecretString(material.get("personal_access_token").textValue()));
            },
            null);
    return new AirtableClient(
        baseUrl,
        provider,
        transport == null
            ? new ProviderHttpClient(
                REQUEST_TIMEOUT,
                baseUrl.startsWith("http://")
                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                    : AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit,
        interval,
        pageSize);
  }

  /** Read one record by base, table, and record ID. */
  public Query<GetRecordInput, Record> getRecord() {
    return new GetRecordQuery(this);
  }

  /** Read one filtered page. */
  public Query<ListRecordsInput, RecordPage> listRecords() {
    return new ListRecordsQuery(this);
  }

  /** Update absolute field values on one to ten records in a table. */
  public Mutation<UpdateRecordsInput, UpdatedRecords> updateRecords() {
    return new UpdateRecordsOperation(this);
  }

  /** Append one record with bounded retries. */
  public Mutation<CreateRecordInput, Record> createRecord() {
    return new CreateRecordOperation(this);
  }

  /** Merge records by one to three identifying fields. */
  public Mutation<UpsertRecordsInput, UpsertedRecords> upsertRecords() {
    return new UpsertRecordsOperation(this);
  }

  /** Delete one record using its stable ID. */
  public Mutation<DeleteRecordInput, DeletedRecord> deleteRecord() {
    return new DeleteRecordOperation(this);
  }

  private final Map<String, Long> nextRequest = new HashMap<>();

  synchronized long reserveRequest(String baseId) {
    long now = System.nanoTime();
    if (nextRequest.size() >= 256) nextRequest.values().removeIf(slot -> slot - now <= 0);
    long wait = Math.max(0, nextRequest.getOrDefault(baseId, now) - now);
    if (wait <= Duration.ofSeconds(2).toNanos())
      nextRequest.put(baseId, now + wait + Duration.ofMillis(200).toNanos());
    return wait;
  }

  synchronized void holdAfterRateLimit(String baseId) {
    nextRequest.merge(baseId, System.nanoTime() + Duration.ofSeconds(30).toNanos(), Math::max);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Airtable operation definition", error);
    }
  }

  String token(Call call)
      throws CredentialFailure,
          CredentialUnavailable,
          ReauthorizationRequiredException,
          InterruptedException {
    final AirtableCredentials keys;
    try {
      keys = credentials.resolve(call);
    } catch (ObjectNotFoundException
        | CredentialBrokerRejectedException
        | ConnectionNotSelectedException invalid) {
      throw new CredentialFailure();
    } catch (ReauthorizationRequiredException revoked) {
      throw revoked;
    } catch (IOException | RuntimeException unavailable) {
      throw new CredentialUnavailable();
    }
    if (keys == null) throw new CredentialFailure();
    String token = keys.personalAccessToken.reveal();
    if (token.isEmpty() || !ProviderHttp.isHeaderSafeCredential(token))
      throw new CredentialFailure();
    return token;
  }

  ProviderHttpResponse send(String method, String path, String token, long deadline, byte[] body)
      throws IOException {
    Duration remaining = Duration.ofNanos(deadline - System.nanoTime());
    if (remaining.compareTo(Duration.ofSeconds(3)) < 0) throw new AttemptExpired();
    Duration timeout = remaining.compareTo(REQUEST_TIMEOUT) < 0 ? remaining : REQUEST_TIMEOUT;
    ProviderHttpRequest.Builder request =
        ProviderHttpRequest.newBuilder(method, origin + path)
            .timeout(timeout)
            .header("Accept", "application/json")
            .header("Authorization", "Bearer " + token);
    if (body != null) request.header("Content-Type", "application/json").body(body);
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
        AirtableClient.class.getResourceAsStream("/META-INF/dex-connectors/airtable/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Airtable resource", e);
    }
  }
}
