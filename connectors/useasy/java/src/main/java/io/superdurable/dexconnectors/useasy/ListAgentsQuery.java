// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class ListAgentsQuery implements Query<ListAgentsInput, ListAgentsOutput> {
  private final UseasyClient client;
  private final QueryDefinition definition =
      UseasyClient.definition("listAgents", QueryDefinition.class);

  ListAgentsQuery(UseasyClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<ListAgentsOutput> invoke(Call call, ListAgentsInput input)
      throws InterruptedException {
    UseasyCredentials credentials;
    try {
      credentials = client.credentials.resolve(call);
      if (!credentials.appId.reveal().matches("[0-9]{1,32}")
          || !credentials.secretKey.reveal().matches("[!-~]{1,512}"))
        return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    if (input == null) return branch("defect", FailureKind.VALIDATION);
    long page = input.page == 0 ? 1 : input.page;
    long size = input.pageSize == 0 ? 20 : input.pageSize;
    if (page < 1 || page > 50000 || size < 1 || size > 100)
      return branch("defect", FailureKind.VALIDATION);
    String timestamp = Long.toString(client.clock.instant().getEpochSecond());
    String nonce = Integer.toString(client.nonce.getAsInt());
    String appId = credentials.appId.reveal();
    String body =
        UseasyClient.JSON.createObjectNode().put("page", page).put("pageSize", size).toString();
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder("POST", client.origin + "/openapi/platform/v1/agent/list")
            .header("Accept", "application/json")
            .header("Content-Type", "application/json;charset=utf-8")
            .header("Appid", appId)
            .header("Timestamp", timestamp)
            .header("Nonce", nonce)
            .header("Signature", sign(credentials.secretKey.reveal(), appId + timestamp + nonce))
            .body(body.getBytes(StandardCharsets.UTF_8))
            .build();
    try {
      return page(UseasyResponse.fetch(client, request), page, size);
    } catch (UseasyResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  private QueryAttempt<ListAgentsOutput> page(JsonNode wire, long page, long size)
      throws UseasyResponse.FailureResponse {
    String code = UseasyResponse.string(wire, "code");
    JsonNode success = UseasyResponse.field(wire, "success");
    if (code.isEmpty() || (success != null && !success.isNull() && !success.isBoolean()))
      throw UseasyResponse.protocol();
    if (success == null || !success.asBoolean() || !"200".equals(code))
      return branch("providerRejected", FailureKind.PROVIDER_REJECTION);
    JsonNode data = UseasyResponse.field(wire, "data");
    if (data == null || !data.isObject()) throw UseasyResponse.protocol();
    JsonNode rows = UseasyResponse.field(data, "list");
    JsonNode pagination = UseasyResponse.field(data, "page");
    if (rows == null
        || !rows.isArray()
        || rows.size() > size
        || pagination == null
        || !pagination.isObject()) throw UseasyResponse.protocol();
    long total = count(pagination, "total"), pages = count(pagination, "totalPage");
    if (count(pagination, "pageNumber") != page
        || count(pagination, "pageSize") <= 0
        || total < 0
        || pages < 0) throw UseasyResponse.protocol();
    List<AgentSummary> agents = new ArrayList<>();
    for (JsonNode row : rows) {
      String id = UseasyResponse.string(row, "_id"),
          number = UseasyResponse.string(row, "agentNumber");
      Long status = UseasyResponse.integer(row, "status");
      if (id.isEmpty()
          || number.isEmpty()
          || id.getBytes(StandardCharsets.UTF_8).length > 128
          || number.getBytes(StandardCharsets.UTF_8).length > 128
          || status == null
          || (status != 0 && status != 1)) throw UseasyResponse.protocol();
      agents.add(new AgentSummary(id, number, status == 1));
    }
    return QueryAttempt.branch(
        "listed", new ListAgentsOutput(agents, page, total, pages), Receipt.empty(), null);
  }

  private static long count(JsonNode page, String field) throws UseasyResponse.FailureResponse {
    Long value = UseasyResponse.integer(page, field);
    return value == null ? 0 : value;
  }

  private static String sign(String secret, String material) {
    try {
      Mac mac = Mac.getInstance("HmacSHA256");
      mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.US_ASCII), "HmacSHA256"));
      return Base64.getEncoder()
          .encodeToString(mac.doFinal(material.getBytes(StandardCharsets.US_ASCII)));
    } catch (GeneralSecurityException unavailable) {
      throw new IllegalStateException("HmacSHA256 unavailable", unavailable);
    }
  }

  private static QueryAttempt<ListAgentsOutput> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(
        name,
        new ListAgentsOutput(Collections.emptyList(), 0, 0, 0),
        Receipt.empty(),
        failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(kind, "useasy", "listAgents", "Useasy agent listing could not be completed");
  }
}
