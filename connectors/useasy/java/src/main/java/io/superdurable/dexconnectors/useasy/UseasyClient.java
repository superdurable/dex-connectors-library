// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe Useasy agent query binding. */
public final class UseasyClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://openapi.useasy.cn";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<UseasyCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final java.time.Clock clock;
  final java.util.function.IntSupplier nonce;
  private static final java.security.SecureRandom RANDOM = new java.security.SecureRandom();

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public UseasyClient(CredentialProvider<UseasyCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
        2097152);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public UseasyClient(
      String baseUrl,
      CredentialProvider<UseasyCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(
        baseUrl,
        credentials,
        transport,
        maxResponseBytes,
        Clock.systemUTC(),
        () -> 100000 + RANDOM.nextInt(900000));
  }

  UseasyClient(
      String baseUrl,
      CredentialProvider<UseasyCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock,
      java.util.function.IntSupplier nonce) {
    String origin = baseUrl.isEmpty() ? DEFAULT_ORIGIN : ProviderHttp.validateBaseUrl(baseUrl);
    if (!DEFAULT_ORIGIN.equals(origin) && !(DEFAULT_ORIGIN + "/").equals(origin))
      throw new IllegalArgumentException("Invalid Useasy origin");
    this.origin = DEFAULT_ORIGIN;
    this.clock = Objects.requireNonNull(clock);
    this.nonce = Objects.requireNonNull(nonce);
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Useasy response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static UseasyClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static UseasyClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "useasy".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Useasy connection is missing"));
    if (!"useasy".equals(selected.getProvider()))
      throw new IllegalArgumentException("Useasy connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 10000000000L;
    long limit = 2097152;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Useasy origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Useasy timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Useasy response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Useasy configuration field");
      }
    }
    ProjectCredentialProvider<UseasyCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("useasy", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("app_id").isTextual()
                  || !material.path("secret_key").isTextual())
                throw new IllegalArgumentException("Invalid Useasy credential fields");
              return new UseasyCredentials(
                  new SecretString(material.get("app_id").textValue()),
                  new SecretString(material.get("secret_key").textValue()));
            },
            null);
    return new UseasyClient(
        baseUrl,
        provider,
        transport == null
            ? new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit);
  }

  /** List one page of metadata for contact center agents. */
  public Query<ListAgentsInput, ListAgentsOutput> listAgents() {
    return new ListAgentsQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Useasy operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        UseasyClient.class.getResourceAsStream("/META-INF/dex-connectors/useasy/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Useasy resource", e);
    }
  }
}
