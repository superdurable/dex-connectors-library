// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe LianLianPay payment status query binding. */
public final class LianLianPayClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<LianLianPayCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final Clock clock;
  final String baseUrl;
  static final String PRODUCTION_URL = "https://openapi.lianlianpay.com";

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public LianLianPayClient(CredentialProvider<LianLianPayCredentials> credentials) {
    this(
        PRODUCTION_URL,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        262144,
        Clock.systemUTC());
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public LianLianPayClient(
      String baseUrl,
      CredentialProvider<LianLianPayCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock) {
    this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? PRODUCTION_URL : baseUrl);
    this.clock = Objects.requireNonNull(clock);
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid LianLianPay response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static LianLianPayClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static LianLianPayClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "lianlianpay".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("LianLianPay connection is missing"));
    if (!"lianlianpay".equals(selected.getProvider()))
      throw new IllegalArgumentException("LianLianPay connection provider differs");
    String baseUrl = PRODUCTION_URL;
    long timeout = 15000000000L;
    long limit = 262144;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual())
            throw new IllegalArgumentException("Invalid LianLian Pay endpoint");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid LianLianPay timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid LianLianPay response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown LianLianPay configuration field");
      }
    }
    ProjectCredentialProvider<LianLianPayCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("lianlianpay", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("merchant_id").isTextual()
                  || !material.path("private_key").isTextual())
                throw new IllegalArgumentException("Invalid LianLian Pay credential fields");
              return new LianLianPayCredentials(
                  material.get("merchant_id").textValue(),
                  new SecretString(material.get("private_key").textValue()));
            },
            null);
    return new LianLianPayClient(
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

  /** Read the authorized payment status. */
  public Query<QueryPaymentStatusInput, PaymentStatusResult> queryPaymentStatus() {
    return new QueryPaymentStatusQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid LianLianPay operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        LianLianPayClient.class.getResourceAsStream(
            "/META-INF/dex-connectors/lianlianpay/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid LianLianPay resource", e);
    }
  }
}
