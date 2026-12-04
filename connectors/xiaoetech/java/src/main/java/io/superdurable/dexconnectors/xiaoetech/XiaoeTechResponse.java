// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class XiaoeTechResponse {
  private XiaoeTechResponse() {}

  static JsonNode fetch(XiaoeTechClient client, ProviderHttpRequest request, boolean token)
      throws FailureResponse {
    try (ProviderHttpResponse response = client.transport.send(request)) {
      int status = response.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      if (status == 429) throw new FailureResponse("", FailureKind.RATE_LIMIT, delay);
      if (status == 408 || status >= 500)
        throw new FailureResponse("", FailureKind.AVAILABILITY, token ? Duration.ZERO : delay);
      byte[] bytes = response.readBoundedBody(client.byteLimit);
      if (status != 200)
        throw new FailureResponse(
            "providerRejected",
            token || status == 401
                ? FailureKind.AUTHENTICATION
                : status == 403 ? FailureKind.AUTHORIZATION : FailureKind.PROVIDER_REJECTION,
            Duration.ZERO);
      try {
        JsonNode body = XiaoeTechClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8));
        if (body == null || !body.isObject()) throw protocol();
        return body;
      } catch (IOException malformed) {
        throw protocol();
      }
    } catch (BodyTooLargeException large) {
      throw new FailureResponse("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
    } catch (IOException | AddressRefusalException unavailable) {
      throw new FailureResponse("", FailureKind.AVAILABILITY, Duration.ZERO);
    }
  }

  static FailureResponse providerFailure(long code, boolean category) {
    if (code == 1001) return new FailureResponse("", FailureKind.AVAILABILITY, Duration.ZERO);
    if (code == 1002) return protocol();
    if (code == 2053 || code == 2054)
      return new FailureResponse("", FailureKind.RATE_LIMIT, Duration.ZERO);
    if (code == 2008 && category)
      return new FailureResponse("", FailureKind.AUTHENTICATION, Duration.ZERO);
    FailureKind kind = FailureKind.PROVIDER_REJECTION;
    if ((code >= 2001 && code <= 2006) || code == 2008 || code == 2020)
      kind = FailureKind.AUTHENTICATION;
    if (code == 2017 || code == 2051) kind = FailureKind.AUTHORIZATION;
    return new FailureResponse("providerRejected", kind, Duration.ZERO);
  }

  static JsonNode field(JsonNode obj, String name) {
    JsonNode value = null;
    Iterator<Map.Entry<String, JsonNode>> fields = obj.fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> field = fields.next();
      if (field.getKey().equalsIgnoreCase(name)) value = field.getValue();
    }
    return value;
  }

  static String string(JsonNode obj, String name) throws FailureResponse {
    JsonNode value = field(obj, name);
    if (value == null || value.isNull()) return "";
    if (!value.isTextual()) throw protocol();
    return value.textValue();
  }

  static Long integer(JsonNode obj, String name) throws FailureResponse {
    JsonNode value = field(obj, name);
    if (value == null || value.isNull()) return null;
    if (!value.isIntegralNumber() || !value.canConvertToLong()) throw protocol();
    return value.longValue();
  }

  static FailureResponse protocol() {
    return new FailureResponse("invalidResponse", FailureKind.PROTOCOL, Duration.ZERO);
  }

  static final class FailureResponse extends Exception {
    final String branch;
    final FailureKind kind;
    final Duration delay;

    FailureResponse(String branch, FailureKind kind, Duration delay) {
      this.branch = branch;
      this.kind = kind;
      this.delay = delay;
    }
  }
}
