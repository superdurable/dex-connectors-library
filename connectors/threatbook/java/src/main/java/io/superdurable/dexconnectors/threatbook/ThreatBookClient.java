// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Thread-safe ThreatBook IP reputation query binding. */
public final class ThreatBookClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  final CredentialProvider<ThreatBookCredentials> credentials;
  final ProviderHttpTransport transport;
  final long byteLimit;

  /**
   * Bind the default provider endpoint and resolve application credentials for each Step attempt.
   */
  public ThreatBookClient(CredentialProvider<ThreatBookCredentials> credentials) {
    this(
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
        1048576);
  }

  /** Bind a custom transport and a positive response size limit in bytes. */
  public ThreatBookClient(
      CredentialProvider<ThreatBookCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
      throw new IllegalArgumentException("Invalid ThreatBook response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static ThreatBookClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static ThreatBookClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "threatbook".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("ThreatBook connection is missing"));
    if (!"threatbook".equals(selected.getProvider()))
      throw new IllegalArgumentException("ThreatBook connection provider differs");
    long timeout = 10000000000L;
    long limit = 1048576;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid ThreatBook timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid ThreatBook response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown ThreatBook configuration field");
      }
    }
    ProjectCredentialProvider<ThreatBookCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("threatbook", connectionName),
            material -> {
              if (material.size() != 1 || !material.path("apiKey").isTextual())
                throw new IllegalArgumentException("Missing ThreatBook API key");
              return new ThreatBookCredentials(
                  new SecretString(material.get("apiKey").textValue()));
            },
            null);
    return new ThreatBookClient(
        provider,
        transport == null
            ? new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit);
  }

  /** Check inbound IP reputation. */
  public Query<CheckIPReputationInput, CheckIPReputationOutput> checkIPReputation() {
    return new CheckIPReputationQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid ThreatBook operation definition", error);
    }
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        ThreatBookClient.class.getResourceAsStream("/META-INF/dex-connectors/threatbook/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid ThreatBook resource", e);
    }
  }
}
