// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe Yunda balance query binding. */
public final class YundaClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<YundaCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;
  final Clock clock;

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public YundaClient(CredentialProvider<YundaCredentials> credentials) {
    this(
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        1048576,
        Clock.systemUTC());
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public YundaClient(
      CredentialProvider<YundaCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Clock clock) {
    this.clock = Objects.requireNonNull(clock);
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
      throw new IllegalArgumentException("Invalid Yunda response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static YundaClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static YundaClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "yunda".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Yunda connection is missing"));
    if (!"yunda".equals(selected.getProvider()))
      throw new IllegalArgumentException("Yunda connection provider differs");
    long timeout = 15000000000L;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Yunda timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid Yunda response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown Yunda configuration field");
      }
    }
    ProjectCredentialProvider<YundaCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("yunda", connectionName),
            material -> {
              if (material.size() != 4)
                throw new IllegalArgumentException("Invalid Yunda credential fields");
              for (String name : Arrays.asList("appKey", "appSecret", "partnerID", "baimaSecret"))
                if (!material.path(name).isTextual())
                  throw new IllegalArgumentException("Invalid Yunda credential fields");
              return new YundaCredentials(
                  new SecretString(material.get("appKey").textValue()),
                  new SecretString(material.get("appSecret").textValue()),
                  new SecretString(material.get("partnerID").textValue()),
                  new SecretString(material.get("baimaSecret").textValue()));
            },
            null);
    return new YundaClient(
        provider,
        transport == null
            ? new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit,
        Clock.systemUTC());
  }

  /** Read the authorized waybill balance. */
  public Query<GetWaybillBalanceInput, GetWaybillBalanceOutput> getWaybillBalance() {
    return new GetWaybillBalanceQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid Yunda operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        YundaClient.class.getResourceAsStream("/META-INF/dex-connectors/yunda/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid Yunda resource", e);
    }
  }
}
