// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Dada read-only queries. */
public final class DadaClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_BASE_URL = "https://newopen.imdada.cn";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  private final CredentialProvider<Credentials> credentials;
  private final ProviderHttpTransport transport;
  private final String baseUrl;
  private final int byteLimit;

  /** Bind the default provider endpoint and resolve credentials for each read. */
  public DadaClient(CredentialProvider<Credentials> credentials) {
    this(DEFAULT_BASE_URL, credentials);
  }

  DadaClient(String baseUrl, CredentialProvider<Credentials> credentials) {
    this(
        credentials,
        baseUrl,
        new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
        65536);
  }

  private static AddressPolicy policy(String baseUrl) {
    return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
            .startsWith("http://")
        ? AddressPolicy.PRIVATE_NETWORK_HTTP
        : AddressPolicy.PUBLIC_HTTPS;
  }

  DadaClient(
      CredentialProvider<Credentials> credentials,
      String baseUrl,
      ProviderHttpTransport transport,
      int maxResponseBytes) {
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
    if (!java.net.URI.create(this.baseUrl).getPath().isEmpty())
      throw new IllegalArgumentException("Dada endpoint must be a host root");
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Dada endpoint or response size");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static DadaClient fromProject(LoadedProject project, String connectionName) {
    String baseUrl = DEFAULT_BASE_URL;
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(entry ->
                "dada".equals(entry.getConnectorId())
                    && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Dada connection is missing"));
    if (!"dada".equals(selected.getProvider()))
      throw new IllegalArgumentException("Dada connection provider differs");
    long timeout = 15000000000L;
    int limit = 65536;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Dada API base URL");
          if (!value.textValue().isEmpty())
            baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Dada timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToInt())
            throw new IllegalArgumentException("Invalid Dada response limit");
          if (value.intValue() != 0) limit = value.intValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Dada configuration field");
      }
    }
    ProjectCredentialProvider<Credentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("dada", connectionName),
            material -> {
              if (material.size() != 3
                  || !material.path("sourceID").isTextual()
                  || !material.path("appKey").isTextual()
                  || !material.path("appSecret").isTextual())
                throw new IllegalArgumentException("Invalid credential fields");
              return new Credentials(
                  material.get("appKey").textValue(),
                  new SecretString(material.get("appSecret").textValue()),
                  material.get("sourceID").textValue());
            },
            null);
    return new DadaClient(
        provider,
        baseUrl,
        new ProviderHttpClient(
            Duration.ofNanos(timeout),
            baseUrl.startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS),
        limit);
  }

  /** Read the current status of a Dada delivery order. */
  public Query<QueryOrderStatusInput, OrderStatus> queryOrderStatus() {
    return new QueryOrderStatusQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Dada operation definition", error);
    }
  }

  Credentials resolveCredentials(Call call) throws IOException, InterruptedException {
    return credentials.resolve(call);
  }

  ProviderHttpResponse queryOrder(byte[] envelope) throws IOException, InterruptedException {
    return transport.send(
        ProviderHttpRequest.newBuilder("POST", baseUrl + "/api/order/status/query")
            .header("Accept", "application/json")
            .header("Content-Type", "application/json; charset=utf-8")
            .body(envelope)
            .build());
  }

  int byteLimit() {
    return byteLimit;
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        DadaClient.class.getResourceAsStream("/META-INF/dex-connectors/dada/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Dada resource", e);
    }
  }
}
