// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ThreatBookResponse {
  private ThreatBookResponse() {}

  static CheckIPReputationOutput fetch(
      ThreatBookClient client, ProviderHttpRequest request, String address) throws FailureResponse {
    try (ProviderHttpResponse response = client.transport.send(request)) {
      int status = response.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      if (status == 429) throw new FailureResponse("", FailureKind.RATE_LIMIT, delay);
      if (status == 408 || status >= 500)
        throw new FailureResponse("", FailureKind.AVAILABILITY, delay);
      byte[] bytes = response.readBoundedBody(client.byteLimit);
      JsonNode body;
      try {
        body = ThreatBookClient.JSON.readTree(new String(bytes, StandardCharsets.UTF_8));
      } catch (IOException malformed) {
        throw malformed(status);
      }
      if (body == null || !body.isObject()) throw malformed(status);
      Long code;
      String message;
      JsonNode data;
      CheckIPReputationOutput info = null;
      String resource = null;
      boolean valid = false;
      try {
        code = integer(body, "response_code");
        if (code == null) throw protocol();
        message = string(body, "verbose_msg");
        data = field(body, "data");
        if (data != null && !data.isNull()) {
          if (!data.isObject()) throw protocol();
          Iterator<Map.Entry<String, JsonNode>> entries = data.fields();
          while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            resource = entry.getKey();
            JsonNode value = entry.getValue();
            if (!value.isObject() && !value.isNull()) throw protocol();
            JsonNode verdict = field(value, "is_malicious");
            if (verdict != null && !verdict.isNull() && !verdict.isBoolean()) throw protocol();
            String confidence = string(value, "confidence_level"),
                severity = string(value, "severity");
            List<String> judgments = new ArrayList<>();
            JsonNode labels = field(value, "judgments");
            if (labels != null && !labels.isNull()) {
              if (!labels.isArray()) throw protocol();
              for (JsonNode label : labels) {
                if (!label.isNull() && !label.isTextual()) throw protocol();
                judgments.add(label.asText(""));
              }
            }
            valid =
                verdict != null
                    && verdict.isBoolean()
                    && confidence.getBytes(StandardCharsets.UTF_8).length <= 16
                    && severity.getBytes(StandardCharsets.UTF_8).length <= 16
                    && judgments.size() <= 20
                    && judgments.stream()
                        .allMatch(
                            label ->
                                !label.isEmpty()
                                    && label.getBytes(StandardCharsets.UTF_8).length <= 80);
            info =
                new CheckIPReputationOutput(
                    verdict != null && verdict.asBoolean(), confidence, severity, judgments);
          }
        }
      } catch (FailureResponse bad) {
        throw malformed(status);
      }
      if (code == 2) throw new FailureResponse("noData", FailureKind.NOT_FOUND, Duration.ZERO);
      if (code == -4 && "Frequent Limitation".equals(message))
        throw new FailureResponse("", FailureKind.RATE_LIMIT, delay);
      if (code == -5 || code == -11) throw new FailureResponse("", FailureKind.AVAILABILITY, delay);
      if (code != 0)
        throw new FailureResponse(
            "providerRejected", FailureKind.PROVIDER_REJECTION, Duration.ZERO);
      if (status != 200
          || data == null
          || data.size() != 1
          || !valid
          || !address.equals(CheckIPReputationQuery.canonicalAddress(resource))) throw protocol();
      return info;
    } catch (BodyTooLargeException large) {
      throw new FailureResponse("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
    } catch (IOException | AddressRefusalException unavailable) {
      throw new FailureResponse("", FailureKind.AVAILABILITY, Duration.ZERO);
    }
  }

  private static FailureResponse malformed(int status) {
    if (status == 200) return protocol();
    return new FailureResponse(
        "providerRejected",
        status == 401
            ? FailureKind.AUTHENTICATION
            : status == 403 ? FailureKind.AUTHORIZATION : FailureKind.PROVIDER_REJECTION,
        Duration.ZERO);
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
