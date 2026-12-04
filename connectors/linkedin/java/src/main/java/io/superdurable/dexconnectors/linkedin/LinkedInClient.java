// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** Shared binding for LinkedIn member profiles and renewable project credentials. */
public final class LinkedInClient {
  static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
  private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");
  private final CredentialProvider<LinkedInCredentials> credentials;
  private final ManifestCredentialRefreshDriver<LinkedInCredentials> refresh;
  private final ProviderHttpTransport transport;
  private final String userInfoUrl;
  private final long byteLimit;
  final Duration pollInterval;
  final ProfilePollQuota pollQuota = new ProfilePollQuota();

  /** Bind a UserInfo URL, a caller-owned transport, and a positive response limit in bytes. */
  public LinkedInClient(
      CredentialProvider<LinkedInCredentials> credentials,
      String userInfoUrl,
      ProviderHttpTransport transport,
      long maxResponseBytes) {
    this(credentials, userInfoUrl, transport, maxResponseBytes, Duration.ofMinutes(15));
  }

  /** Bind a UserInfo endpoint and poll interval of at least one minute. */
  public LinkedInClient(
      CredentialProvider<LinkedInCredentials> credentials,
      String userInfoUrl,
      ProviderHttpTransport transport,
      long maxResponseBytes,
      Duration pollInterval) {
    if (pollInterval.compareTo(Duration.ofMinutes(1)) < 0)
      throw new IllegalArgumentException("LinkedIn pollInterval must be at least one minute");
    this.pollInterval = pollInterval;
    this.credentials = Objects.requireNonNull(credentials);
    this.transport = Objects.requireNonNull(transport);
    String validated = ProviderHttp.validateBaseUrl(userInfoUrl);
    URI endpoint = URI.create(validated);
    if (!"https".equalsIgnoreCase(endpoint.getScheme())
        && !("http".equalsIgnoreCase(endpoint.getScheme()) && isLoopback(endpoint.getHost())))
      throw new IllegalArgumentException("LinkedIn requires HTTPS outside loopback");
    this.userInfoUrl = userInfoUrl;
    if (maxResponseBytes <= 0)
      throw new IllegalArgumentException("Invalid LinkedIn endpoint or response size");
    this.byteLimit = maxResponseBytes;
    this.refresh =
        new ManifestCredentialRefreshDriver<>(
            "LinkedIn",
            AUTHORIZATION,
            LinkedInCredentials.FIELDS,
            transport,
            Collections.emptyMap(),
            Instant::now);
  }

  /** Load the connection's settings and bind its refresh-capable project credential provider. */
  public static LinkedInClient fromProject(LoadedProject project, String connectionName) {
    return fromProject(project, connectionName, null);
  }

  static LinkedInClient fromProject(
      LoadedProject project, String connectionName, ProviderHttpTransport transport) {
    ConnectionConfiguration selected =
        project.getConfiguration().getConnections().stream()
            .filter(
                entry ->
                    "linkedin".equals(entry.getConnectorId())
                        && connectionName.equals(entry.getConnectionName()))
            .findFirst()
            .orElseThrow(() -> new IllegalArgumentException("LinkedIn connection is missing"));
    if (!"linkedin".equals(selected.getProvider()))
      throw new IllegalArgumentException("LinkedIn connection provider differs");
    String base = "https://api.linkedin.com/v2/userinfo";
    long interval = Duration.ofMinutes(15).toNanos();
    long timeout = 15000000000L;
    long limit = 1 << 20;
    Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      JsonNode value = field.getValue();
      switch (field.getKey()) {
        case "userInfoUrl":
          if (!value.isTextual())
            throw new IllegalArgumentException("Invalid LinkedIn API URL setting");
          if (!value.textValue().isEmpty()) base = value.textValue();
          break;
        case "pollInterval":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber()
              || !value.canConvertToLong()
              || (value.longValue() != 0 && value.longValue() < 60000000000L))
            throw new IllegalArgumentException("LinkedIn pollInterval must be at least one minute");
          if (value.longValue() != 0) interval = value.longValue();
          break;
        case "timeout":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid LinkedIn timeout setting");
          if (value.longValue() != 0) timeout = value.longValue();
          break;
        case "maxResponseBytes":
          if (value.isTextual() && value.textValue().isEmpty()) break;
          if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Invalid LinkedIn response limit");
          if (value.longValue() != 0) limit = value.longValue();
          break;
        default:
          throw new IllegalArgumentException("Unknown LinkedIn configuration field");
      }
    }
    AddressPolicy policy =
        "http".equalsIgnoreCase(URI.create(base).getScheme())
            ? AddressPolicy.PRIVATE_NETWORK_HTTP
            : AddressPolicy.PUBLIC_HTTPS;
    return new LinkedInClient(
        LinkedInCredentials.fromProject(project, connectionName),
        base,
        transport == null ? new ProviderHttpClient(Duration.ofNanos(timeout), policy) : transport,
        limit,
        Duration.ofNanos(interval));
  }

  private static boolean isLoopback(String host) {
    if ("localhost".equalsIgnoreCase(host)) return true;
    if (host == null) return false;
    String ip =
        host.startsWith("[") && host.endsWith("]") ? host.substring(1, host.length() - 1) : host;
    if (!ProfilePicture.isIpLiteral(ip)) return false;
    try {
      return java.net.InetAddress.getByName(ip).isLoopbackAddress();
    } catch (java.net.UnknownHostException invalid) {
      return false;
    }
  }

  /** Read the connected member's identity and verified email. */
  public Query<GetAuthenticatedProfileInput, AuthenticatedProfile> getAuthenticatedProfile() {
    return new GetAuthenticatedProfileQuery(this);
  }

  QueryDefinition definition() {
    try {
      QueryDefinition value =
          JSON.treeToValue(DEFINITIONS.required("getAuthenticatedProfile"), QueryDefinition.class);
      value.validate();
      return value;
    } catch (IOException invalid) {
      throw new IllegalStateException("Invalid generated LinkedIn definition", invalid);
    }
  }

  LinkedInCredentials accessCredentials(Call call) throws IOException, InterruptedException {
    return Credentials.resolveCredential(credentials, call, refresh);
  }

  boolean canRefreshRejectedToken() {
    return credentials instanceof RejectedCredentialRefreshingProvider;
  }

  LinkedInCredentials renewRejectedToken(Call call) throws IOException, InterruptedException {
    return Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
  }

  ProviderHttpResponse requestUserInfo(String token) throws IOException {
    return transport.send(
        ProviderHttpRequest.newBuilder("GET", userInfoUrl)
            .header("Accept", "application/json")
            .header("Authorization", "Bearer " + token)
            .header("User-Agent", "superdurable-dex-linkedin-connector/0.1")
            .build());
  }

  long byteLimit() {
    return byteLimit;
  }

  private static JsonNode readResource(String name) {
    try (InputStream in =
        LinkedInClient.class.getResourceAsStream("/META-INF/dex-connectors/linkedin/" + name)) {
      return JSON.readTree(Objects.requireNonNull(in));
    } catch (IOException e) {
      throw new IllegalStateException("Invalid LinkedIn resource", e);
    }
  }
}
