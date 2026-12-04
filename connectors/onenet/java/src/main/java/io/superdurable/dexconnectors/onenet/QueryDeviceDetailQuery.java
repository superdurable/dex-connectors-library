// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class QueryDeviceDetailQuery implements Query<QueryDeviceDetailInput, DeviceDetail> {
  private final OneNetClient client;
  private final QueryDefinition definition =
      OneNetClient.definition("queryDeviceDetail", QueryDefinition.class);

  QueryDeviceDetailQuery(OneNetClient client) {
    this.client = client;
    definition.validate();
  }

  public QueryDefinition definition() {
    return definition;
  }

  public QueryAttempt<DeviceDetail> invoke(Call call, QueryDeviceDetailInput input)
      throws InterruptedException {
    OneNetCredentials keys;
    byte[] signingKey;
    try {
      keys = client.credentials.resolve(call);
      if (!keys.userId.matches("[0-9]{1,32}")
          || !keys.productId.matches("[A-Za-z0-9_-]{1,128}")
          || input == null
          || !validDeviceName(input.deviceName))
        return branch("defect", FailureKind.AUTHENTICATION);
      String encoded = keys.accessKey.reveal().replace("\r", "").replace("\n", "");
      signingKey = Base64.getDecoder().decode(encoded);
      if (signingKey.length == 0 || !Base64.getEncoder().encodeToString(signingKey).equals(encoded))
        return branch("defect", FailureKind.AUTHENTICATION);
    } catch (IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    String authorization =
        authorization(
            keys.userId, signingKey, client.clock.instant().plusSeconds(3600).getEpochSecond());
    Map<String, List<String>> query = new TreeMap<>();
    query.put("device_name", Collections.singletonList(input.deviceName));
    query.put("product_id", Collections.singletonList(keys.productId));
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder(
                "GET", client.origin + "/device/detail?" + ProviderHttp.encodeQueryValues(query))
            .header("Authorization", authorization)
            .header("Accept", "application/json")
            .build();
    try {
      return decode(OneNetResponse.fetch(client, request), keys.accessKey.reveal(), authorization);
    } catch (OneNetResponse.FailureResponse issue) {
      return issue.branch.isEmpty()
          ? QueryAttempt.retry(failure(issue.kind), issue.delay)
          : branch(issue.branch, issue.kind);
    }
  }

  private static boolean validDeviceName(String value) {
    if (value == null
        || value.isEmpty()
        || !StandardCharsets.UTF_8.newEncoder().canEncode(value)
        || value.getBytes(StandardCharsets.UTF_8).length > 256) return false;
    return !space(value.codePointAt(0))
        && !space(value.codePointBefore(value.length()))
        && value.codePoints().noneMatch(Character::isISOControl);
  }

  private static boolean space(int ch) {
    return Character.isWhitespace(ch) || Character.isSpaceChar(ch) || ch == 0x85;
  }

  private static String authorization(String userId, byte[] key, long expiry) {
    String resource = "userid/" + userId;
    String text = expiry + "\nsha256\n" + resource + "\n2022-05-01";
    try {
      Mac mac = Mac.getInstance("HmacSHA256");
      mac.init(new SecretKeySpec(key, "HmacSHA256"));
      String sign =
          Base64.getEncoder().encodeToString(mac.doFinal(text.getBytes(StandardCharsets.UTF_8)));
      return "version=2022-05-01&res=userid%2F"
          + userId
          + "&et="
          + expiry
          + "&method=sha256&"
          + ProviderHttp.encodeQueryValues(
              Collections.singletonMap("sign", Collections.singletonList(sign)));
    } catch (GeneralSecurityException unavailable) {
      throw new IllegalStateException("HMAC-SHA256 unavailable", unavailable);
    }
  }

  private static QueryAttempt<DeviceDetail> decode(JsonNode wire, String key, String authorization)
      throws OneNetResponse.FailureResponse {
    Long code = integer(wire, "code");
    JsonNode data = OneNetResponse.field(wire, "data");
    String product = "", name = "", desc = "", created = "", last = "";
    Long status = null;
    if (data != null && !data.isNull()) {
      if (!data.isObject()) throw OneNetResponse.protocol();
      product = OneNetResponse.string(data, "pid");
      name = OneNetResponse.string(data, "name");
      desc = OneNetResponse.string(data, "desc");
      created = OneNetResponse.string(data, "create_time");
      last = OneNetResponse.string(data, "last_time");
      status = integer(data, "status");
    }
    if (code == null) throw OneNetResponse.protocol();
    if (code != 0) return branch("providerRejected", FailureKind.PROVIDER_REJECTION);
    if (product.isEmpty() || name.isEmpty() || status == null || status < 0 || status > 2)
      throw OneNetResponse.protocol();
    for (String field : Arrays.asList(product, name, desc, created, last)) {
      if (field.contains(key) || field.contains(authorization)) throw OneNetResponse.protocol();
    }
    return QueryAttempt.branch(
        "found",
        new DeviceDetail(product, name, status.intValue(), desc, created, last),
        Receipt.empty());
  }

  private static Long integer(JsonNode obj, String key) throws OneNetResponse.FailureResponse {
    JsonNode value = OneNetResponse.field(obj, key);
    if (value == null || value.isNull()) return null;
    if (!value.isIntegralNumber() || !value.canConvertToLong()) throw OneNetResponse.protocol();
    return value.longValue();
  }

  private static QueryAttempt<DeviceDetail> branch(String branch, FailureKind kind) {
    return QueryAttempt.branch(
        branch, new DeviceDetail("", "", 0, "", "", ""), Receipt.empty(), failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "onenet", "queryDeviceDetail", "OneNET device detail request could not be completed");
  }
}
