// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe XiaoeTech category query binding. */
public final class XiaoeTechClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://api.xiaoe-tech.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<XiaoeTechCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final AccessTokenCache tokens = new AccessTokenCache();

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public XiaoeTechClient(CredentialProvider<XiaoeTechCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
        4194304);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public XiaoeTechClient(
      String baseUrl,
      CredentialProvider<XiaoeTechCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this.origin = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_ORIGIN : baseUrl);
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
      throw new IllegalArgumentException("Invalid XiaoeTech response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static XiaoeTechClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static XiaoeTechClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "xiaoetech".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("XiaoeTech connection is missing"));
    if (!"xiaoetech".equals(selected.getProvider()))
      throw new IllegalArgumentException("XiaoeTech connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 10000000000L;
    long limit = 4194304;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid XiaoeTech origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid XiaoeTech timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid XiaoeTech response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown XiaoeTech configuration field");
      }
    }
    ProjectCredentialProvider<XiaoeTechCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("xiaoetech", connectionName),
            material -> {
              java.util.Iterator<String> names = material.fieldNames();
              while (names.hasNext()) {
                String name = names.next();
                if (!Arrays.asList("client_id", "secret_key", "app_id").contains(name)
                    || !material.path(name).isTextual())
                  throw new IllegalArgumentException("Invalid XiaoeTech credential fields");
              }
              return new XiaoeTechCredentials(
                  material.path("client_id").asText(""),
                  new SecretString(material.path("secret_key").asText("")),
                  material.path("app_id").asText(""));
            },
            null);
    return new XiaoeTechClient(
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

  /** Read the authorized root goods categories. */
  public Query<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOutput>
      listRootGoodsCategories() {
    return new ListRootGoodsCategoriesQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid XiaoeTech operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        XiaoeTechClient.class.getResourceAsStream("/META-INF/dex-connectors/xiaoetech/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid XiaoeTech resource", e);
    }
  }
}
