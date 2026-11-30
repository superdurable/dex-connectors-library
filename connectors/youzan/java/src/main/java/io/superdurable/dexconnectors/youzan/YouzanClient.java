// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Youzan read-only queries. */
public final class YouzanClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://open.youzanyun.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  private final CredentialProvider<YouzanCredentials> credentials;
  private final ProviderHttpTransport transport;
  private final long byteLimit;
  private final String origin;

  /** Bind the default provider endpoint and resolve credentials for each read. */
  public YouzanClient(CredentialProvider<YouzanCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        65536);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public YouzanClient(
      String baseUrl,
      CredentialProvider<YouzanCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this.origin =
        ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_ORIGIN : baseUrl)
            .replaceAll("/+$", "");
    if (!java.net.URI.create(origin).getRawPath().isEmpty())
      throw new IllegalArgumentException("Invalid Youzan origin");
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Youzan response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static YouzanClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static YouzanClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "youzan".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Youzan connection is missing"));
    if (!"youzan".equals(selected.getProvider()))
      throw new IllegalArgumentException("Youzan connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 15000000000L;
    long limit = 65536;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Youzan origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Youzan timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Youzan response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Youzan configuration field");
      }
    }
    ProjectCredentialProvider<YouzanCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("youzan", connectionName),
            material -> {
              if (material.size() != 1 || !material.path("accessToken").isTextual())
                throw new IllegalArgumentException("Invalid Youzan credential fields");
              return new YouzanCredentials(
                  new SecretString(material.get("accessToken").textValue()));
            },
            null);
    return new YouzanClient(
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

  /** Read the authorized shop identity. */
  public Query<GetShopBasicInput, ShopBasic> getShopBasic() {
    return new ShopBasicQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Youzan operation definition", error);
    }
  }

  ProviderHttpResponse lookup(Call call) throws IOException, InterruptedException {
    YouzanCredentials keys;
    try {
      keys = credentials.resolve(call);
    } catch (IOException | RuntimeException unavailable) {
      throw new CredentialFailure();
    }
    if (keys == null) throw new CredentialFailure();
    String token = keys.accessToken.reveal();
    if (token.isEmpty()
        || token.length() > 4096
        || !token.chars().allMatch(c -> c >= 33 && c <= 126)) throw new CredentialFailure();
    String query =
        ProviderHttp.encodeQueryValues(
            Collections.singletonMap("access_token", Collections.singletonList(token)));
    return transport.send(
        ProviderHttpRequest.newBuilder("POST", origin + "/api/youzan.shop.basic.get/3.0.0?" + query)
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
            .body("{}".getBytes(java.nio.charset.StandardCharsets.UTF_8))
            .build());
  }

  static final class CredentialFailure extends IOException {}

  long byteLimit() {
    return byteLimit;
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        YouzanClient.class.getResourceAsStream("/META-INF/dex-connectors/youzan/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Youzan resource", e);
    }
  }
}
