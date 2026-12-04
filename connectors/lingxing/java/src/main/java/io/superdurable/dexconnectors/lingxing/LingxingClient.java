// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe Lingxing authorized store query binding. */
public final class LingxingClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://openapi.lingxing.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<LingxingCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final java.time.Clock clock;
  final LingxingTokens tokens;

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public LingxingClient(CredentialProvider<LingxingCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        1048576);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public LingxingClient(
      String baseUrl,
      CredentialProvider<LingxingCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(baseUrl, credentials, transport, maxResponseBytes, Clock.systemUTC());
  }

  LingxingClient(
      String baseUrl,
      CredentialProvider<LingxingCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock) {
    String origin = baseUrl.isEmpty() ? DEFAULT_ORIGIN : ProviderHttp.validateBaseUrl(baseUrl);
    if (origin.endsWith("/")) origin = origin.substring(0, origin.length() - 1);
    this.origin = origin;
    this.clock = Objects.requireNonNull(clock);
    this.tokens = new LingxingTokens(this);
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Lingxing response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static LingxingClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static LingxingClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "lingxing".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Lingxing connection is missing"));
    if (!"lingxing".equals(selected.getProvider()))
      throw new IllegalArgumentException("Lingxing connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 15000000000L;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Lingxing origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Lingxing timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Lingxing response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Lingxing configuration field");
      }
    }
    ProjectCredentialProvider<LingxingCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("lingxing", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("app_id").isTextual()
                  || !material.path("app_secret").isTextual())
                throw new IllegalArgumentException("Invalid Lingxing credential fields");
              return new LingxingCredentials(
                  new SecretString(material.get("app_id").textValue()),
                  new SecretString(material.get("app_secret").textValue()));
            },
            null);
    return new LingxingClient(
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
        Clock.systemUTC());
  }

  /** List authorized stores for the connected ERP account. */
  public Query<ListStoresInput, StoreList> listStores() {
    return new ListStoresQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Lingxing operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        LingxingClient.class.getResourceAsStream("/META-INF/dex-connectors/lingxing/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Lingxing resource", e);
    }
  }
}
