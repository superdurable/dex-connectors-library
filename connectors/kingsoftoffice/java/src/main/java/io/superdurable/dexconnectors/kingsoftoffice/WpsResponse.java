// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class WpsResponse {
  final JsonNode wire;
  final Duration delay;

  private WpsResponse(JsonNode wire, Duration delay) {
    this.wire = wire;
    this.delay = delay;
  }

  static WpsResponse fetch(WpsClient client, ProviderHttpRequest request) throws FailureResponse {
    try (ProviderHttpResponse response = client.transport.send(request)) {
      int status = response.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      if (status == 429) throw new FailureResponse("", FailureKind.RATE_LIMIT, delay);
      if (status == 408 || status >= 500)
        throw new FailureResponse("", FailureKind.AVAILABILITY, delay);
      if (status != 200) {
        FailureKind kind =
            status == 401
                ? FailureKind.AUTHENTICATION
                : status == 403
                    ? FailureKind.AUTHORIZATION
                    : status == 400 || status == 404 || status == 422
                        ? FailureKind.VALIDATION
                        : FailureKind.PROVIDER_REJECTION;
        throw new FailureResponse("providerRejected", kind, Duration.ZERO);
      }
      byte[] bytes = response.readBoundedBody(client.byteLimit);
      try {
        JsonNode body = WpsClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8));
        if (body == null || !body.isObject()) throw protocol();
        return new WpsResponse(body, delay);
      } catch (IOException malformed) {
        throw protocol();
      }
    } catch (BodyTooLargeException large) {
      throw new FailureResponse("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
    } catch (IOException | AddressRefusalException unavailable) {
      throw new FailureResponse("", FailureKind.AVAILABILITY, Duration.ZERO);
    }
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
