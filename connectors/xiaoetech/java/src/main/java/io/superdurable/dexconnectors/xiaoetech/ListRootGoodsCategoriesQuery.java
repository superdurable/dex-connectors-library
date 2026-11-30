// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;

final class ListRootGoodsCategoriesQuery
    implements Query<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOutput> {
  private final XiaoeTechClient client;
  private final QueryDefinition definition =
      XiaoeTechClient.definition("listRootGoodsCategories", QueryDefinition.class);

  ListRootGoodsCategoriesQuery(XiaoeTechClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<ListRootGoodsCategoriesOutput> invoke(
      Call call, ListRootGoodsCategoriesInput input) throws InterruptedException {
    XiaoeTechCredentials credentials;
    try {
      credentials = client.credentials.resolve(call);
      if (credentials == null
          || !opaque(credentials.clientId)
          || credentials.secretKey == null
          || !opaque(credentials.secretKey.reveal())
          || !opaque(credentials.appId)) return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    try {
      String access = client.tokens.resolve(client, credentials);
      byte[] payload =
          XiaoeTechClient.JSON
              .createObjectNode()
              .put("access_token", access)
              .put("parent_id", 0)
              .toString()
              .getBytes(StandardCharsets.UTF_8);
      JsonNode wire =
          XiaoeTechResponse.fetch(
              client,
              ProviderHttpRequest.newBuilder(
                      "POST", client.origin + "/xe.goods.category.list/2.0.0")
                  .header("Content-Type", "application/json")
                  .header("Accept", "application/json")
                  .body(payload)
                  .build(),
              false);
      Long code = XiaoeTechResponse.integer(wire, "code");
      JsonNode data = XiaoeTechResponse.field(wire, "data");
      if (code == null || (data != null && !data.isNull() && !data.isArray()))
        throw XiaoeTechResponse.protocol();
      java.util.List<GoodsCategory> categories = new java.util.ArrayList<>();
      if (data != null && data.isArray()) {
        if (code == 0 && data.size() > 1000) throw XiaoeTechResponse.protocol();
        for (JsonNode item : data) {
          if (!item.isNull() && !item.isObject()) throw XiaoeTechResponse.protocol();
          Long id = XiaoeTechResponse.integer(item, "id"),
              children = XiaoeTechResponse.integer(item, "has_children"),
              parent = XiaoeTechResponse.integer(item, "parent_id");
          String title = XiaoeTechResponse.string(item, "title");
          if (code == 0) {
            if (id == null
                || id <= 0
                || title
                    .codePoints()
                    .allMatch(c -> c == 0x85 || Character.isSpaceChar(c) || (c >= 9 && c <= 13))
                || title.getBytes(StandardCharsets.UTF_8).length > 512
                || children == null
                || (children != 0 && children != 1)
                || parent == null
                || parent != 0) throw XiaoeTechResponse.protocol();
            categories.add(new GoodsCategory(id, title, children == 1));
          }
        }
      }
      if (code == 2008) client.tokens.invalidate(access);
      if (code != 0) throw XiaoeTechResponse.providerFailure(code, true);
      if (data == null || data.isNull()) throw XiaoeTechResponse.protocol();
      return QueryAttempt.branch(
          "listed", new ListRootGoodsCategoriesOutput(categories), Receipt.empty(), null);
    } catch (XiaoeTechResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  static String escape(String value) {
    try {
      return java.net.URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
    } catch (java.io.UnsupportedEncodingException unavailable) {
      throw new IllegalStateException(unavailable);
    }
  }

  static boolean opaque(String value) {
    return value != null && value.matches("[!-~]{1,512}");
  }

  private static QueryAttempt<ListRootGoodsCategoriesOutput> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(
        name,
        new ListRootGoodsCategoriesOutput(java.util.Collections.emptyList()),
        Receipt.empty(),
        failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind,
        "xiaoetech",
        "listRootGoodsCategories",
        "XiaoeTech category query could not be completed");
  }
}
