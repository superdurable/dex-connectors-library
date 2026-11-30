// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe WPS folder query binding with a per-client application token cache. */
public final class WpsClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://openapi.wps.cn";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<WpsCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final String origin;

  final int pageSize;
  final boolean signing;
  final ApplicationTokenCache tokens = new ApplicationTokenCache();

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public WpsClient(CredentialProvider<WpsCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        1048576,
        100,
        false);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public WpsClient(
      String baseUrl,
      CredentialProvider<WpsCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      int pageSize,
      boolean requestSigningEnabled) {
    if (pageSize < 1 || pageSize > 500) throw new IllegalArgumentException("Invalid WPS page size");
    this.pageSize = pageSize;
    this.signing = requestSigningEnabled;
    this.origin =
        ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_ORIGIN : baseUrl)
            .replaceAll("/+$", "");
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid Wps response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static WpsClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static WpsClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(entry ->
                "kingsoftoffice".equals(entry.getConnectorId())
                    && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Wps connection is missing"));
    if (!"kingsoftoffice".equals(selected.getProvider()))
      throw new IllegalArgumentException("Wps connection provider differs");
    String baseUrl = DEFAULT_ORIGIN;
    long timeout = 15000000000L;
    int pageSize = 100;
    boolean signing = false;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid Wps origin");
          baseUrl = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Wps timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "pageSize":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToInt())
            throw new IllegalArgumentException("Invalid WPS page size");
          if (value.intValue() != 0) pageSize = value.intValue();
          break;
        case "requestSigningEnabled":
          if (!value.isBoolean())
            throw new IllegalArgumentException("Invalid WPS request signing setting");
          signing = value.booleanValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Wps response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Wps configuration field");
      }
    }
    ProjectCredentialProvider<WpsCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("kingsoftoffice", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("app_id").isTextual()
                  || !material.path("app_key").isTextual())
                throw new IllegalArgumentException("Invalid Wps credential fields");
              return new WpsCredentials(
                  material.get("app_id").textValue(),
                  new SecretString(material.get("app_key").textValue()));
            },
            null);
    return new WpsClient(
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
        pageSize,
        signing);
  }

  /** List one page of metadata under the selected drive and folder. */
  public Query<ListFolderFilesInput, ListFolderFilesOutput> listFolderFiles() {
    return new ListFolderFilesQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Wps operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        WpsClient.class.getResourceAsStream("/META-INF/dex-connectors/kingsoftoffice/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Wps resource", e);
    }
  }
}
