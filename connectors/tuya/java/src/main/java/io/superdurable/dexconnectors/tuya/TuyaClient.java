// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe Tuya device detail query binding. */
public final class TuyaClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://openapi.tuyacn.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<TuyaCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final java.time.Clock clock;
  final java.util.function.Supplier<byte[]> nonce;

  private static java.util.function.Supplier<byte[]> secureNonce() {
    java.security.SecureRandom random = new java.security.SecureRandom();
    return () -> {
      byte[] bytes = new byte[16];
      random.nextBytes(bytes);
      return bytes;
    };
  }

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public TuyaClient(CredentialProvider<TuyaCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
        1048576);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public TuyaClient(
      String endpoint,
      CredentialProvider<TuyaCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(endpoint, credentials, transport, maxResponseBytes, Clock.systemUTC(), secureNonce());
  }

  TuyaClient(
      String endpoint,
      CredentialProvider<TuyaCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock,
      java.util.function.Supplier<byte[]> nonce) {
    String origin = endpoint.isEmpty() ? DEFAULT_ORIGIN : endpoint;
    if (!Arrays.asList(
            "https://openapi.tuyacn.com",
            "https://openapi.tuyaus.com",
            "https://openapi-ueaz.tuyaus.com",
            "https://openapi.tuyaeu.com",
            "https://openapi-weaz.tuyaeu.com",
            "https://openapi.tuyain.com",
            "https://openapi-sg.iotbing.com")
        .contains(origin)) throw new IllegalArgumentException("Unknown Tuya data center");
    this.nonce = Objects.requireNonNull(nonce);
    this.origin = origin;
    this.clock = Objects.requireNonNull(clock);

    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
      throw new IllegalArgumentException("Invalid Tuya response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static TuyaClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static TuyaClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "tuya".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Tuya connection is missing"));
    if (!"tuya".equals(selected.getProvider()))
      throw new IllegalArgumentException("Tuya connection provider differs");
    String endpoint = DEFAULT_ORIGIN;
    long timeout = 10000000000L;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "endpoint":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Tuya origin");
          endpoint = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Tuya timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Tuya response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Tuya configuration field");
      }
    }
    ProjectCredentialProvider<TuyaCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("tuya", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("client_id").isTextual()
                  || !material.path("client_secret").isTextual())
                throw new IllegalArgumentException("Invalid Tuya credential fields");
              return new TuyaCredentials(
                  new SecretString(material.get("client_id").textValue()),
                  new SecretString(material.get("client_secret").textValue()));
            },
            null);
    return new TuyaClient(
        endpoint,
        provider,
        transport == null
            ? new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit,
        Clock.systemUTC(),
        secureNonce());
  }

  /** Read one device linked to the project. */
  public Query<GetDeviceDetailsInput, DeviceDetail> getDeviceDetails() {
    return new GetDeviceDetailsQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Tuya operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        TuyaClient.class.getResourceAsStream("/META-INF/dex-connectors/tuya/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Tuya resource", e);
    }
  }
}
