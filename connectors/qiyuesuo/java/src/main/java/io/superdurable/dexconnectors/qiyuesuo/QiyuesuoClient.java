// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe Qiyuesuo contract query binding. */
public final class QiyuesuoClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://openapi.qiyuesuo.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<QiyuesuoCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final java.time.Clock clock;
  final java.util.function.Supplier<String> nonce;

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public QiyuesuoClient(CredentialProvider<QiyuesuoCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
        2097152);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public QiyuesuoClient(
      String baseUrl,
      CredentialProvider<QiyuesuoCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(
        baseUrl,
        credentials,
        transport,
        maxResponseBytes,
        Clock.systemUTC(),
        () -> UUID.randomUUID().toString());
  }

  QiyuesuoClient(
      String baseUrl,
      CredentialProvider<QiyuesuoCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock,
      java.util.function.Supplier<String> nonce) {
    String origin = baseUrl.isEmpty() ? DEFAULT_ORIGIN : ProviderHttp.validateBaseUrl(baseUrl);
    if (origin.endsWith("/")) origin = origin.substring(0, origin.length() - 1);
    if (!DEFAULT_ORIGIN.equals(origin) && !"https://openapi.qiyuesuo.cn".equals(origin))
      throw new IllegalArgumentException("Invalid Qiyuesuo origin");
    this.origin = origin;
    this.clock = Objects.requireNonNull(clock);
    this.nonce = Objects.requireNonNull(nonce);
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Qiyuesuo response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static QiyuesuoClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static QiyuesuoClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "qiyuesuo".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Qiyuesuo connection is missing"));
    if (!"qiyuesuo".equals(selected.getProvider()))
      throw new IllegalArgumentException("Qiyuesuo connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 10000000000L;
    long limit = 2097152;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Qiyuesuo origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Qiyuesuo timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Qiyuesuo response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Qiyuesuo configuration field");
      }
    }
    ProjectCredentialProvider<QiyuesuoCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("qiyuesuo", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("app_token").isTextual()
                  || !material.path("app_secret").isTextual())
                throw new IllegalArgumentException("Invalid Qiyuesuo credential fields");
              return new QiyuesuoCredentials(
                  new SecretString(material.get("app_token").textValue()),
                  new SecretString(material.get("app_secret").textValue()));
            },
            null);
    return new QiyuesuoClient(
        baseUrl,
        provider,
        transport == null
            ? new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit);
  }

  /** List one page of metadata for contracts. */
  public Query<ListContractsInput, ListContractsOutput> listContracts() {
    return new ListContractsQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Qiyuesuo operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        QiyuesuoClient.class.getResourceAsStream("/META-INF/dex-connectors/qiyuesuo/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Qiyuesuo resource", e);
    }
  }
}
