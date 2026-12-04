// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe KingsoftCloud IAM user query binding. */
public final class KingsoftCloudClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://iam.api.ksyun.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<KingsoftCloudCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final java.time.Clock clock;
  final String region;
  final String service;

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public KingsoftCloudClient(CredentialProvider<KingsoftCloudCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
        262144);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public KingsoftCloudClient(
      String baseUrl,
      CredentialProvider<KingsoftCloudCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(
        baseUrl,
        credentials,
        transport,
        maxResponseBytes,
        "cn-beijing-6",
        "iam",
        Clock.systemUTC());
  }

  KingsoftCloudClient(
      String baseUrl,
      CredentialProvider<KingsoftCloudCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      String region,
      String service,
      Clock clock) {
    String origin = baseUrl.isEmpty() ? DEFAULT_ORIGIN : ProviderHttp.validateBaseUrl(baseUrl);
    if (origin.endsWith("/")) origin = origin.substring(0, origin.length() - 1);
    this.origin = origin;
    this.clock = Objects.requireNonNull(clock);
    this.region = region.isEmpty() ? "cn-beijing-6" : region;
    this.service = service.isEmpty() ? "iam" : service;
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid KingsoftCloud response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static KingsoftCloudClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static KingsoftCloudClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "kingsoftcloud".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("KingsoftCloud connection is missing"));
    if (!"kingsoftcloud".equals(selected.getProvider()))
      throw new IllegalArgumentException("KingsoftCloud connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    String region = "cn-beijing-6", service = "iam";
    long timeout = 10000000000L;
    long limit = 262144;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "region":
        case "service":
          if (!value.isTextual())
            throw new IllegalArgumentException("Invalid Kingsoft Cloud signing scope");
          if (field.getKey().equals("region")) region = value.textValue();
          else service = value.textValue();
          break;
        case "baseUrl":
          if (!value.isTextual())
            throw new IllegalArgumentException("Invalid KingsoftCloud origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid KingsoftCloud timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid KingsoftCloud response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown KingsoftCloud configuration field");
      }
    }
    ProjectCredentialProvider<KingsoftCloudCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("kingsoftcloud", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("access_key_id").isTextual()
                  || !material.path("secret_access_key").isTextual())
                throw new IllegalArgumentException("Invalid KingsoftCloud credential fields");
              return new KingsoftCloudCredentials(
                  new SecretString(material.get("access_key_id").textValue()),
                  new SecretString(material.get("secret_access_key").textValue()));
            },
            null);
    return new KingsoftCloudClient(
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
        region,
        service,
        Clock.systemUTC());
  }

  /** List one page of metadata for users. */
  public Query<ListUsersInput, ListUsersOutput> listUsers() {
    return new ListUsersQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid KingsoftCloud operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        KingsoftCloudClient.class.getResourceAsStream(
            "/META-INF/dex-connectors/kingsoftcloud/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid KingsoftCloud resource", e);
    }
  }
}
