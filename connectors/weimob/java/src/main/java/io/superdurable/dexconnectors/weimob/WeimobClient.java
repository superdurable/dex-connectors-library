// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe Weimob store query binding. */
public final class WeimobClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://dopen.weimob.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<WeimobCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final StoreTokenCache tokens = new StoreTokenCache();

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public WeimobClient(CredentialProvider<WeimobCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
        65536);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public WeimobClient(
      String baseUrl,
      CredentialProvider<WeimobCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this.origin = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_ORIGIN : baseUrl);
    java.net.URI uri = java.net.URI.create(origin);
    if (!uri.getRawPath().isEmpty()) throw new IllegalArgumentException("Invalid Weimob origin");
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Weimob response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static WeimobClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static WeimobClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "weimob".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Weimob connection is missing"));
    if (!"weimob".equals(selected.getProvider()))
      throw new IllegalArgumentException("Weimob connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 10000000000L;
    long limit = 65536;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Weimob origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Weimob timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Weimob response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Weimob configuration field");
      }
    }
    ProjectCredentialProvider<WeimobCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("weimob", connectionName),
            material -> {
              java.util.Iterator<String> names = material.fieldNames();
              while (names.hasNext()) {
                String name = names.next();
                if (!Arrays.asList("clientID", "clientSecret", "shopID").contains(name)
                    || !material.path(name).isTextual())
                  throw new IllegalArgumentException("Invalid Weimob credential fields");
              }
              return new WeimobCredentials(
                  material.path("clientID").asText(""),
                  new SecretString(material.path("clientSecret").asText("")),
                  material.path("shopID").asText(""));
            },
            null);
    return new WeimobClient(
        baseUrl,
        provider,
        transport == null
            ? new ProviderHttpClient(
                Duration.ofNanos(timeout),
                baseUrl.startsWith("http://")
                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                    : AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit);
  }

  /** Read the authorized store profile. */
  public Query<GetStoreBasicInput, StoreBasic> getStoreBasic() {
    return new GetStoreBasicQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Weimob operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        WeimobClient.class.getResourceAsStream("/META-INF/dex-connectors/weimob/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Weimob resource", e);
    }
  }
}
