// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.time.Duration;
import java.util.*;
import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;

final class ListStoresQuery implements Query<ListStoresInput, StoreList> {
  private final LingxingClient client;
  private final QueryDefinition definition =
      LingxingClient.definition("listStores", QueryDefinition.class);

  ListStoresQuery(LingxingClient client) {
    this.client = client;
    definition.validate();
  }

  public QueryDefinition definition() {
    return definition;
  }

  public QueryAttempt<StoreList> invoke(Call call, ListStoresInput input)
      throws InterruptedException {
    String id, secret;
    try {
      LingxingCredentials keys = client.credentials.resolve(call);
      id = keys.appId.reveal();
      secret = keys.appSecret.reveal();
      if (!(id.length() == 16 || id.length() == 24 || id.length() == 32)
          || !LingxingTokens.printable(id)
          || !LingxingTokens.printable(secret)) return branch("defect", FailureKind.AUTHENTICATION);
    } catch (IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    try {
      String token = client.tokens.resolve(id, secret);
      String timestamp = Long.toString(client.clock.instant().getEpochSecond());
      Map<String, List<String>> query = new TreeMap<>();
      query.put("app_key", Collections.singletonList(id));
      query.put("timestamp", Collections.singletonList(timestamp));
      query.put("sign", Collections.singletonList(signature(id, token, timestamp)));
      String path = "/erp/sc/data/seller/lists?" + ProviderHttp.encodeQueryValues(query);
      ProviderHttpRequest request =
          ProviderHttpRequest.newBuilder("GET", client.origin + path)
              .header("Accept", "application/json")
              .header("Authorization", "Bearer " + token)
              .build();
      return project(LingxingResponse.fetch(client, request, false), id, secret, token);
    } catch (LingxingResponse.FailureResponse issue) {
      return issue.branch.isEmpty()
          ? QueryAttempt.retry(failure(issue.kind), issue.delay)
          : branch(issue.branch, issue.kind);
    }
  }

  private static String signature(String id, String token, String timestamp) {
    String canonical = "access_token=" + token + "&app_key=" + id + "&timestamp=" + timestamp;
    StringBuilder upper = new StringBuilder(32);
    for (byte b : LingxingTokens.digest("MD5", canonical))
      upper.append(String.format(Locale.ROOT, "%02X", b));
    try {
      Cipher cipher = Cipher.getInstance("AES/ECB/PKCS5Padding");
      cipher.init(
          Cipher.ENCRYPT_MODE, new SecretKeySpec(id.getBytes(StandardCharsets.US_ASCII), "AES"));
      return Base64.getEncoder()
          .encodeToString(cipher.doFinal(upper.toString().getBytes(StandardCharsets.US_ASCII)));
    } catch (GeneralSecurityException unavailable) {
      throw new IllegalStateException(
          "Required Lingxing signing algorithm unavailable", unavailable);
    }
  }

  private static QueryAttempt<StoreList> project(
      JsonNode response, String id, String secret, String token)
      throws LingxingResponse.FailureResponse {
    long code = LingxingTokens.code(LingxingResponse.field(response, "code"));
    JsonNode data = LingxingResponse.field(response, "data");
    if (data == null || data.isNull()) {
      if (code == 0) throw LingxingResponse.protocol();
    } else if (!data.isArray()) throw LingxingResponse.protocol();
    List<Store> stores = new ArrayList<>();
    if (data != null && data.isArray()) {
      for (JsonNode item : data) {
        if (!item.isObject() && !item.isNull()) throw LingxingResponse.protocol();
        long sid = number(item, "sid");
        String name = LingxingResponse.string(item, "name"),
            region = LingxingResponse.string(item, "region"),
            country = LingxingResponse.string(item, "country");
        JsonNode status = LingxingResponse.field(item, "status");
        long state = number(item, "status");
        if (code == 0) {
          if (sid <= 0
              || name.isEmpty()
              || status == null
              || status.isNull()
              || state < 0
              || state > 3) throw LingxingResponse.protocol();
          if (stores.size() < 200) {
            for (String field : Arrays.asList(name, region, country)) {
              if (field.contains(id) || field.contains(secret) || field.contains(token))
                throw LingxingResponse.protocol();
            }
            stores.add(new Store(sid, name, region, country, (int) state));
          }
        }
      }
    }
    if (code == 3001008) return QueryAttempt.retry(failure(FailureKind.RATE_LIMIT), Duration.ZERO);
    if (code != 0) return branch("providerRejected", FailureKind.PROVIDER_REJECTION);
    return QueryAttempt.branch("listed", new StoreList(stores, data.size() > 200), Receipt.empty());
  }

  private static long number(JsonNode obj, String key) throws LingxingResponse.FailureResponse {
    JsonNode v = LingxingResponse.field(obj, key);
    if (v == null || v.isNull()) return 0;
    if (!v.isIntegralNumber() || !v.canConvertToLong()) throw LingxingResponse.protocol();
    return v.longValue();
  }

  private static QueryAttempt<StoreList> branch(String branch, FailureKind kind) {
    return QueryAttempt.branch(
        branch, new StoreList(Collections.emptyList(), false), Receipt.empty(), failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "lingxing", "listStores", "Lingxing store listing could not be completed");
  }
}
