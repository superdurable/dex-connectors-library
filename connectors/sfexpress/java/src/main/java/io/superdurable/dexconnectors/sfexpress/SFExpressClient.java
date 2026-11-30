// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe SFExpress route history query binding. */
public final class SFExpressClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String DEFAULT_ORIGIN = "https://bspgw.sf-express.com";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<SFExpressCredentials> credentials;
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
  public SFExpressClient(CredentialProvider<SFExpressCredentials> credentials) {
    this(
        DEFAULT_ORIGIN,
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        1048576);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public SFExpressClient(
      String endpoint,
      CredentialProvider<SFExpressCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(endpoint, credentials, transport, maxResponseBytes, Clock.systemUTC(), secureNonce());
  }

  SFExpressClient(
      String endpoint,
      CredentialProvider<SFExpressCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock,
      java.util.function.Supplier<byte[]> nonce) {
    String origin = ProviderHttp.validateBaseUrl(endpoint.isEmpty() ? DEFAULT_ORIGIN : endpoint);
    this.nonce = Objects.requireNonNull(nonce);
    this.origin = origin;
    this.clock = Objects.requireNonNull(clock);

    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid SFExpress response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static SFExpressClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static SFExpressClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "sfexpress".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("SFExpress connection is missing"));
    if (!"sfexpress".equals(selected.getProvider()))
      throw new IllegalArgumentException("SFExpress connection provider differs");
    String endpoint = DEFAULT_ORIGIN;
    long timeout = 15000000000L;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "baseUrl":
          if (!value.isTextual()) throw new IllegalArgumentException("Invalid SFExpress origin");
          endpoint = value.textValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid SFExpress timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid SFExpress response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown SFExpress configuration field");
      }
    }
    ProjectCredentialProvider<SFExpressCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("sfexpress", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("partner_id").isTextual()
                  || !material.path("checkword").isTextual())
                throw new IllegalArgumentException("Invalid SFExpress credential fields");
              return new SFExpressCredentials(
                  material.get("partner_id").textValue(),
                  new SecretString(material.get("checkword").textValue()));
            },
            null);
    return new SFExpressClient(
        endpoint,
        provider,
        transport == null
            ? new ProviderHttpClient(
                Duration.ofNanos(timeout),
                endpoint.startsWith("http://")
                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                    : AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit,
        Clock.systemUTC(),
        secureNonce());
  }

  /** Read standard routes for one waybill. */
  public Query<QueryRoutesInput, RouteQueryResult> queryRoutes() {
    return new QueryRoutesQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid SFExpress operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        SFExpressClient.class.getResourceAsStream("/META-INF/dex-connectors/sfexpress/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid SFExpress resource", e);
    }
  }
}
