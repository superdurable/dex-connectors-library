// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe OneNet device detail query binding. */
public final class OneNetClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://iot-api.heclouds.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<OneNetCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final java.time.Clock clock;

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public OneNetClient(CredentialProvider<OneNetCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        65536);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public OneNetClient(
      String baseUrl,
      CredentialProvider<OneNetCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(baseUrl, credentials, transport, maxResponseBytes, Clock.systemUTC());
  }

  OneNetClient(
      String baseUrl,
      CredentialProvider<OneNetCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock) {
    String origin = baseUrl.isEmpty() ? DEFAULT_ORIGIN : ProviderHttp.validateBaseUrl(baseUrl);
    if (origin.endsWith("/")) origin = origin.substring(0, origin.length() - 1);
    if (!java.net.URI.create(origin).getRawPath().isEmpty())
      throw new IllegalArgumentException("OneNET API origin must be a host root");
    this.origin = origin;
    this.clock = Objects.requireNonNull(clock);

    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid OneNet response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static OneNetClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static OneNetClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "onenet".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("OneNet connection is missing"));
    if (!"onenet".equals(selected.getProvider()))
      throw new IllegalArgumentException("OneNet connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 15000000000L;
    long limit = 65536;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid OneNet origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid OneNet timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid OneNet response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown OneNet configuration field");
      }
    }
    ProjectCredentialProvider<OneNetCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("onenet", connectionName),
            material -> {
              if (material.size() != 3
                  || !material.path("userId").isTextual()
                  || !material.path("accessKey").isTextual()
                  || !material.path("productId").isTextual())
                throw new IllegalArgumentException("Invalid OneNET credential fields");
              return new OneNetCredentials(
                  material.get("userId").textValue(),
                  new SecretString(material.get("accessKey").textValue()),
                  material.get("productId").textValue());
            },
            null);
    return new OneNetClient(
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

  /** Read one device in the configured product. */
  public Query<QueryDeviceDetailInput, DeviceDetail> queryDeviceDetail() {
    return new QueryDeviceDetailQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid OneNet operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        OneNetClient.class.getResourceAsStream("/META-INF/dex-connectors/onenet/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid OneNet resource", e);
    }
  }
}
