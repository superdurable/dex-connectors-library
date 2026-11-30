// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.*;

final class ListUsersQuery implements Query<ListUsersInput, ListUsersOutput> {
  private final KingsoftCloudClient client;
  private final QueryDefinition definition =
      KingsoftCloudClient.definition("listUsers", QueryDefinition.class);

  ListUsersQuery(KingsoftCloudClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<ListUsersOutput> invoke(Call call, ListUsersInput input)
      throws InterruptedException {
    if (input == null) return branch("defect", FailureKind.VALIDATION);
    String marker = input.marker == null ? "" : input.marker;
    if (input.maxItems < 0
        || input.maxItems > 100
        || marker.getBytes(StandardCharsets.UTF_8).length > 320
        || EDGE_SPACE.matcher(marker).find()) return branch("defect", FailureKind.VALIDATION);
    KingsoftCloudCredentials credentials;
    try {
      credentials = client.credentials.resolve(call);
      if (!credentials.accessKeyId.reveal().matches("[!-~]{1,512}")
          || !credentials.secretAccessKey.reveal().matches("[!-~]{1,512}"))
        return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    Map<String, List<String>> params = new TreeMap<>();
    params.put("Accesskey", Collections.singletonList(credentials.accessKeyId.reveal()));
    params.put("Action", Collections.singletonList("ListUsers"));
    params.put("Region", Collections.singletonList(client.region));
    params.put("Service", Collections.singletonList(client.service));
    params.put("Version", Collections.singletonList("2015-11-01"));
    params.put(
        "Timestamp",
        Collections.singletonList(
            client.clock.instant().truncatedTo(java.time.temporal.ChronoUnit.SECONDS).toString()));
    params.put("SignatureVersion", Collections.singletonList("1.0"));
    params.put("SignatureMethod", Collections.singletonList("HMAC-SHA256"));
    params.put(
        "MaxItems",
        Collections.singletonList(Long.toString(input.maxItems == 0 ? 100 : input.maxItems)));
    if (!marker.isEmpty()) params.put("Marker", Collections.singletonList(marker));
    params.put(
        "Signature", Collections.singletonList(sign(params, credentials.secretAccessKey.reveal())));
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder("GET", client.origin + "/?" + canonicalQuery(params))
            .header("Accept", "application/json")
            .build();
    try {
      return page(KingsoftCloudResponse.fetch(client, request));
    } catch (KingsoftCloudResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  private static final java.util.regex.Pattern EDGE_SPACE =
      java.util.regex.Pattern.compile("(?U)^\\s|\\s\\z");

  private QueryAttempt<ListUsersOutput> page(JsonNode wire)
      throws KingsoftCloudResponse.FailureResponse {
    JsonNode result = KingsoftCloudResponse.field(wire, "ListUserResult");
    if (result == null || !result.isObject()) throw KingsoftCloudResponse.protocol();
    JsonNode container = KingsoftCloudResponse.field(result, "Users");
    if (container == null || !container.isObject()) throw KingsoftCloudResponse.protocol();
    JsonNode truncated = KingsoftCloudResponse.field(result, "IsTruncated");
    if (truncated != null && !truncated.isNull() && !truncated.isBoolean())
      throw KingsoftCloudResponse.protocol();
    boolean hasMore = truncated != null && truncated.asBoolean();
    String marker = KingsoftCloudResponse.string(result, "Marker");
    if (hasMore && marker.isEmpty()) throw KingsoftCloudResponse.protocol();
    JsonNode members = KingsoftCloudResponse.field(container, "member");
    List<IAMUser> users = new ArrayList<>();
    if (members != null && !members.isNull()) {
      if (!members.isArray() || members.size() > 100) throw KingsoftCloudResponse.protocol();
      for (JsonNode member : members) {
        String id = KingsoftCloudResponse.string(member, "UserId");
        String name = KingsoftCloudResponse.string(member, "UserName");
        if (id.isEmpty() || name.isEmpty()) throw KingsoftCloudResponse.protocol();
        users.add(new IAMUser(id, name));
      }
    }
    return QueryAttempt.branch(
        "listed",
        new ListUsersOutput(users, hasMore, hasMore ? marker : ""),
        Receipt.empty(),
        null);
  }

  private static String canonicalQuery(Map<String, List<String>> parameters) {
    return ProviderHttp.encodeQueryValues(parameters).replace("+", "%20");
  }

  private static String sign(Map<String, List<String>> parameters, String secret) {
    try {
      javax.crypto.Mac mac = javax.crypto.Mac.getInstance("HmacSHA256");
      mac.init(
          new javax.crypto.spec.SecretKeySpec(
              secret.getBytes(StandardCharsets.US_ASCII), "HmacSHA256"));
      byte[] digest = mac.doFinal(canonicalQuery(parameters).getBytes(StandardCharsets.US_ASCII));
      StringBuilder signature = new StringBuilder(64);
      for (byte value : digest) signature.append(String.format(Locale.ROOT, "%02x", value));
      return signature.toString();
    } catch (GeneralSecurityException unavailable) {
      throw new IllegalStateException("HmacSHA256 unavailable", unavailable);
    }
  }

  private static QueryAttempt<ListUsersOutput> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(
        name,
        new ListUsersOutput(Collections.emptyList(), false, ""),
        Receipt.empty(),
        failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind,
        "kingsoftcloud",
        "listUsers",
        "KingsoftCloud IAM user listing could not be completed");
  }
}
