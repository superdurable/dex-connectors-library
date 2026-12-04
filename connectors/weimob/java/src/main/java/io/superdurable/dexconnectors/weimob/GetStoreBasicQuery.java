// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;

final class GetStoreBasicQuery implements Query<GetStoreBasicInput, StoreBasic> {
  private final WeimobClient client;
  private final QueryDefinition definition =
      WeimobClient.definition("getStoreBasic", QueryDefinition.class);

  GetStoreBasicQuery(WeimobClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<StoreBasic> invoke(Call call, GetStoreBasicInput input)
      throws InterruptedException {
    WeimobCredentials credentials;
    try {
      credentials = client.credentials.resolve(call);
      if (credentials == null
          || !opaque(credentials.clientId)
          || credentials.clientSecret == null
          || !opaque(credentials.clientSecret.reveal())
          || !credentials.shopId.matches("[0-9]{0,20}"))
        return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    try {
      String access = client.tokens.resolve(client, credentials);
      JsonNode wire =
          WeimobResponse.fetch(
              client,
              request(client.origin + "/apigw/bos/v2.0/info/get?accesstoken=" + escape(access))
                  .header("Accept", "application/json")
                  .build(),
              false);
      JsonNode code = WeimobResponse.field(wire, "code"), data = WeimobResponse.field(wire, "data");
      if (code == null || !code.isObject() || (data != null && !data.isNull() && !data.isObject()))
        throw WeimobResponse.protocol();
      String status = WeimobResponse.string(code, "errcode");
      WeimobResponse.string(code, "errmsg");
      if (data == null || data.isNull()) data = WeimobClient.JSON.createObjectNode();
      Long id = WeimobResponse.integer(data, "bosId");
      String name = WeimobResponse.string(data, "bosName"),
          logo = WeimobResponse.string(data, "bosLogo"),
          description = WeimobResponse.string(data, "desc");
      if (status.isEmpty()) throw WeimobResponse.protocol();
      if (!status.equals("0")) throw WeimobResponse.rejected();
      if (id == null || id <= 0 || name.isEmpty()) throw WeimobResponse.protocol();
      return QueryAttempt.branch(
          "found", new StoreBasic(id, name, logo, description), Receipt.empty(), null);
    } catch (WeimobResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  static ProviderHttpRequest.Builder request(String url) {
    return ProviderHttpRequest.newBuilder("POST", url)
        .header("Content-Type", "application/json; charset=utf-8")
        .body("{}".getBytes(StandardCharsets.US_ASCII));
  }

  static String escape(String value) {
    try {
      return java.net.URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
    } catch (java.io.UnsupportedEncodingException unavailable) {
      throw new IllegalStateException(unavailable);
    }
  }

  static boolean opaque(String value) {
    return value != null && value.matches("[!-~]{1,4096}");
  }

  private static QueryAttempt<StoreBasic> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(name, new StoreBasic(0, "", "", ""), Receipt.empty(), failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "weimob", "getStoreBasic", "Weimob store query could not be completed");
  }
}
