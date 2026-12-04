// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for VariFlight read-only queries. */
public final class VariFlightClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final String ENDPOINT = "https://open-al.variflight.com/api/flight";
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  private final CredentialProvider<VariFlightCredentials> credentials;
  private final ProviderHttpTransport transport;
  private final long byteLimit;

  /** Bind the default provider endpoint and resolve credentials for each read. */
  public VariFlightClient(CredentialProvider<VariFlightCredentials> credentials) {
    this(
        credentials,
        new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
        1048576);
  }

  /** Bind a custom transport and a positive response size limit of at most 16 MiB. */
  public VariFlightClient(
      CredentialProvider<VariFlightCredentials> credentials,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20))
      throw new IllegalArgumentException("Invalid VariFlight response size limit");
    this.byteLimit = maxResponseBytes;
  }

  /** Load the connection's settings and bind its project credential provider. */
  public static VariFlightClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static VariFlightClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "variflight".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("VariFlight connection is missing"));
    if (!"variflight".equals(selected.getProvider()))
      throw new IllegalArgumentException("VariFlight connection provider differs");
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
            throw new IllegalArgumentException("Invalid VariFlight timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid VariFlight response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown VariFlight configuration field");
      }
    }
    ProjectCredentialProvider<VariFlightCredentials> provider =
        new ProjectCredentialProvider<>(
            project.getConnections(),
            new ConnectionKey("variflight", connectionName),
            material -> {
              if (material.size() != 2
                  || !material.path("appID").isTextual()
                  || !material.path("appSecurity").isTextual())
                throw new IllegalArgumentException("Invalid credential fields");
              return new VariFlightCredentials(
                  new SecretString(material.get("appID").textValue()),
                  new SecretString(material.get("appSecurity").textValue()));
            },
            null);
    return new VariFlightClient(
        provider,
        transport == null
            ? new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
            : transport,
        limit);
  }

  /** Read flight status for a local departure date. */
  public Query<GetFlightStatusInput, GetFlightStatusOutput> getFlightStatus() {
    return new FlightStatusQuery(this);
  }

  static <T> T definition(String name, Class<T> type) {
    try {
      return JSON.treeToValue(DEFINITIONS.required(name), type);
    } catch (IOException error) {
      throw new IllegalStateException("Invalid VariFlight operation definition", error);
    }
  }

  VariFlightCredentials signingCredentials(Call call)
      throws InterruptedException, CredentialFailure {
    VariFlightCredentials keys;
    try {
      keys = credentials.resolve(call);
    } catch (IOException | RuntimeException unavailable) {
      throw new CredentialFailure();
    }
    if (keys == null
        || !validCredential(keys.appID.reveal())
        || !validCredential(keys.appSecurity.reveal())) throw new CredentialFailure();
    return keys;
  }

  private static boolean validCredential(String value) {
    return !value.isEmpty()
        && value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length <= 1024
        && !value.matches("(?sU)^\\s.*|.*\\s$")
        && value.chars().noneMatch(c -> c < 32 || c == 127);
  }

  ProviderHttpResponse lookup(GetFlightStatusInput input, VariFlightCredentials keys)
      throws IOException {
    String app = keys.appID.reveal();
    String canonical =
        "appid="
            + app
            + "&date="
            + input.departureDate
            + "&fnum="
            + input.flightNumber
            + "&lang=EN";
    Map<String, List<String>> query = new TreeMap<>();
    query.put("appid", Collections.singletonList(app));
    query.put("date", Collections.singletonList(input.departureDate));
    query.put("fnum", Collections.singletonList(input.flightNumber));
    query.put("lang", Collections.singletonList("EN"));
    query.put(
        "token", Collections.singletonList(md5Hex(md5Hex(canonical + keys.appSecurity.reveal()))));
    return transport.send(
        ProviderHttpRequest.newBuilder(
                "GET", ENDPOINT + "?" + ProviderHttp.encodeQueryValues(query))
            .header("Accept", "application/json")
            .build());
  }

  private static String md5Hex(String value) {
    try {
      byte[] bytes =
          java.security.MessageDigest.getInstance("MD5")
              .digest(value.getBytes(java.nio.charset.StandardCharsets.UTF_8));
      StringBuilder hex = new StringBuilder(32);
      for (byte b : bytes) hex.append(String.format(java.util.Locale.ROOT, "%02x", b & 255));
      return hex.toString();
    } catch (java.security.NoSuchAlgorithmException unavailable) {
      throw new IllegalStateException("VariFlight requires MD5", unavailable);
    }
  }

  static final class CredentialFailure extends IOException {}

  long byteLimit() {
    return byteLimit;
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        VariFlightClient.class.getResourceAsStream("/META-INF/dex-connectors/variflight/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid VariFlight resource", e);
    }
  }
}
