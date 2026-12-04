// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.math.BigDecimal;
import java.time.*;
import java.util.*;

final class GenerateContentQuery implements Query<GenerateContentRequest, GenerateContentResponse> {
  private final GeminiClient client;
  private final QueryDefinition definition =
      GeminiClient.definition("generateContent", QueryDefinition.class);
  private static final Set<String> POLICY =
      new HashSet<>(
          Arrays.asList(
              "SAFETY",
              "RECITATION",
              "LANGUAGE",
              "BLOCKLIST",
              "PROHIBITED_CONTENT",
              "SPII",
              "IMAGE_SAFETY",
              "IMAGE_PROHIBITED_CONTENT",
              "IMAGE_RECITATION",
              "IMAGE_OTHER",
              "ESCALATION",
              "PUP_LIMITED_DISABLED"));
  private static final Usage ZERO_USAGE = new Usage(0, 0, 0, 0, 0);
  private static final GenerateContentResponse EMPTY =
      new GenerateContentResponse("", "", "", "", "", ZERO_USAGE);

  GenerateContentQuery(GeminiClient client) {
    this.client = client;
    definition.validate();
  }

  public QueryDefinition definition() {
    return definition;
  }

  static String modelId(String name) {
    String id = name.startsWith("models/") ? name.substring(7) : name;
    if (!id.matches("[A-Za-z0-9][A-Za-z0-9._-]{0,127}"))
      throw new IllegalArgumentException("Invalid Gemini model");
    return id;
  }

  public QueryAttempt<GenerateContentResponse> invoke(Call call, GenerateContentRequest input)
      throws InterruptedException {
    String model;
    byte[] body;
    try {
      if (input == null) throw new IllegalArgumentException("Gemini input required");
      model = input.model.isEmpty() ? client.model : modelId(input.model);
      body = payload(input);
    } catch (IOException | IllegalArgumentException invalid) {
      return failed(
          "defect", FailureKind.VALIDATION, "Invalid Gemini generation input", Receipt.empty());
    }
    ProviderHttpRequest request;
    try {
      request =
          client
              .request(call, "POST", "/models/" + model + ":generateContent")
              .header("Content-Type", "application/json")
              .body(body)
              .build();
    } catch (IOException | RuntimeException invalid) {
      return failed(
          "defect", FailureKind.AUTHENTICATION, "Gemini credential unavailable", Receipt.empty());
    }
    try (ProviderHttpResponse response = client.transport.send(request)) {
      String id = response.getHeaders().first("X-Goog-Request-Id");
      if (id == null || id.isEmpty()) id = response.getHeaders().first("X-Request-Id");
      Receipt receipt =
          Receipt.newBuilder()
              .callId(call.getId())
              .provider("gemini")
              .providerRequestId(id == null ? "" : id)
              .build();
      if (response.getStatusCode() < 200 || response.getStatusCode() >= 300)
        return statusAttempt(response, receipt);
      byte[] bytes;
      try {
        bytes = response.readBoundedBody(client.byteLimit);
      } catch (BodyTooLargeException large) {
        return failed(
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Gemini response exceeded configured limit",
            receipt);
      }
      try {
        return classify(GeminiClient.JSON.readTree(bytes), receipt);
      } catch (IOException invalid) {
        return failed(
            "invalidResponse", FailureKind.PROTOCOL, "Invalid Gemini response JSON", receipt);
      }
    } catch (IOException | AddressRefusalException interrupted) {
      return QueryAttempt.retry(
          problem(FailureKind.TRANSPORT, "Gemini request interrupted"), Duration.ZERO);
    }
  }

  private static byte[] payload(GenerateContentRequest input) throws IOException {
    if (input.contents.isEmpty()
        || input.maxOutputTokens < 0
        || input.thinkingBudget != null && input.thinkingBudget < -1
        || input.temperature != null
            && (!Double.isFinite(input.temperature)
                || input.temperature < 0
                || input.temperature > 2))
      throw new IllegalArgumentException("Invalid generation settings");
    for (Content content : input.contents) {
      if (content == null
          || !(content.role.isEmpty()
              || content.role.equals("user")
              || content.role.equals("model"))
          || content.parts.isEmpty())
        throw new IllegalArgumentException("Invalid conversation turn");
      for (Part part : content.parts)
        if (part == null || part.text.isEmpty())
          throw new IllegalArgumentException("Blank content part");
    }
    ObjectNode body = GeminiClient.JSON.createObjectNode();
    body.set("contents", GeminiClient.JSON.valueToTree(input.contents));
    if (!input.systemInstruction.isEmpty())
      body.putObject("systemInstruction")
          .putArray("parts")
          .addObject()
          .put("text", input.systemInstruction);
    ObjectNode config = GeminiClient.JSON.createObjectNode();
    if (input.responseJsonSchema != null) {
      if (!input.responseMimeType.isEmpty() && !input.responseMimeType.equals("application/json"))
        throw new IllegalArgumentException("Schema requires JSON response");
      config.set("responseJsonSchema", input.responseJsonSchema);
      config.put("responseMimeType", "application/json");
    } else if (!input.responseMimeType.isEmpty())
      config.put("responseMimeType", input.responseMimeType);
    if (input.temperature != null) config.put("temperature", input.temperature);
    if (input.maxOutputTokens > 0) config.put("maxOutputTokens", input.maxOutputTokens);
    if (input.thinkingBudget != null)
      config.putObject("thinkingConfig").put("thinkingBudget", input.thinkingBudget);
    if (config.size() > 0) body.set("generationConfig", config);
    return GeminiClient.JSON.writeValueAsBytes(body);
  }

  private static QueryAttempt<GenerateContentResponse> classify(JsonNode document, Receipt receipt)
      throws IOException {
    JsonNode root = object(document), usage = object(root.path("usageMetadata"));
    Usage tokens =
        new Usage(
            number(usage, "promptTokenCount"),
            number(usage, "candidatesTokenCount"),
            number(usage, "thoughtsTokenCount"),
            number(usage, "cachedContentTokenCount"),
            number(usage, "totalTokenCount"));
    String id = text(root, "responseId"), model = text(root, "modelVersion");
    receipt = receipt.toBuilder().providerObjectId(id).build();
    String block = text(object(root.path("promptFeedback")), "blockReason");
    String finish = "", visible = "", branch = "invalidResponse";
    FailureKind kind = FailureKind.PROTOCOL;
    JsonNode candidates = array(root.path("candidates"));
    String firstReason = "";
    StringBuilder firstText = new StringBuilder();
    int index = 0;
    for (JsonNode candidate : candidates) {
      String reason = text(object(candidate), "finishReason");
      if (index == 0) firstReason = reason;
      JsonNode parts = array(object(candidate.path("content")).path("parts"));
      for (JsonNode part : parts) {
        String snippet = text(object(part), "text");
        JsonNode thought = part.path("thought");
        if (!absent(thought) && !thought.isBoolean()) throw new IOException("Invalid thought flag");
        if (index == 0 && !thought.asBoolean(false)) firstText.append(snippet);
      }
      index++;
    }
    if (!block.isEmpty() && !block.equals("BLOCK_REASON_UNSPECIFIED")) {
      if (providerEnum(block)) {
        branch = "blocked";
        kind = FailureKind.PROVIDER_REJECTION;
      } else block = "";
    } else {
      block = "";
      if (providerEnum(firstReason)) {
        finish = firstReason;
        if (finish.equals("STOP") && firstText.length() > 0) {
          branch = "generated";
          kind = null;
          visible = firstText.toString();
        } else if (finish.equals("MAX_TOKENS")) {
          branch = "truncated";
          kind = FailureKind.RESPONSE_TOO_LARGE;
          visible = firstText.toString();
        } else if (POLICY.contains(finish)) {
          branch = "blocked";
          kind = FailureKind.PROVIDER_REJECTION;
        }
      }
    }
    return QueryAttempt.branch(
        branch,
        new GenerateContentResponse(id, model, visible, finish, block, tokens),
        receipt,
        kind == null ? null : problem(kind, "Gemini returned " + branch));
  }

  private static boolean absent(JsonNode node) {
    return node == null || node.isMissingNode() || node.isNull();
  }

  private static JsonNode object(JsonNode value) throws IOException {
    if (absent(value)) return MissingNode.getInstance();
    if (!value.isObject()) throw new IOException("Expected object");
    return value;
  }

  private static JsonNode array(JsonNode value) throws IOException {
    if (!absent(value) && !value.isArray()) throw new IOException("Expected array");
    return value;
  }

  private static String text(JsonNode obj, String name) throws IOException {
    return FileSearchQuery.text(obj, name);
  }

  private static long number(JsonNode obj, String name) throws IOException {
    JsonNode n = obj.path(name);
    if (absent(n)) return 0;
    if (!n.isIntegralNumber() || !n.canConvertToLong())
      throw new IOException("Invalid token count");
    return n.longValue();
  }

  private static boolean providerEnum(String value) {
    return value.matches("[A-Z][A-Z0-9_]{0,63}");
  }

  private static QueryAttempt<GenerateContentResponse> statusAttempt(
      ProviderHttpResponse response, Receipt receipt) {
    int status = response.getStatusCode();
    String reason = "", code = "";
    Duration delay = Duration.ZERO;
    try {
      JsonNode envelope = GeminiClient.JSON.readTree(response.readBoundedBody(65536));
      if (envelope != null) {
        if (envelope.isArray()) envelope = envelope.path(0);
        JsonNode error = envelope.path("error");
        String token = error.path("status").asText("");
        if (providerEnum(token)) code = token;
        for (JsonNode detail : error.path("details")) {
          switch (detail.path("@type").asText("")) {
            case "type.googleapis.com/google.rpc.ErrorInfo":
              String candidate = detail.path("reason").asText("");
              if (providerEnum(candidate)) reason = candidate;
              break;
            case "type.googleapis.com/google.rpc.RetryInfo":
              delay = protoDelay(detail.path("retryDelay").asText(""));
              break;
            default:
              break;
          }
        }
      }
    } catch (IOException unavailable) {
      /* The HTTP status still determines the outcome. */
    }
    boolean retry = status == 408 || status == 429 || status >= 500 && status != 501;
    FailureKind kind;
    if (status == 401 || reason.equals("API_KEY_INVALID")) kind = FailureKind.AUTHENTICATION;
    else
      switch (status) {
        case 403:
          kind = FailureKind.AUTHORIZATION;
          break;
        case 404:
          kind = FailureKind.NOT_FOUND;
          break;
        case 409:
          kind = FailureKind.CONFLICT;
          break;
        case 429:
          kind = FailureKind.RATE_LIMIT;
          break;
        default:
          kind = retry ? FailureKind.AVAILABILITY : FailureKind.PROVIDER_REJECTION;
      }
    Failure failure =
        problem(kind, "Gemini returned HTTP " + status + (code.isEmpty() ? "" : " " + code));
    if (retry) {
      if (delay.isZero())
        delay =
            ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      return QueryAttempt.retry(failure, delay);
    }
    return QueryAttempt.branch("providerRejected", EMPTY, receipt, failure);
  }

  private static Duration protoDelay(String value) {
    if (!value.matches("[0-9]{1,10}(\\.[0-9]{1,9})?s")) return Duration.ZERO;
    BigDecimal seconds =
        new BigDecimal(value.substring(0, value.length() - 1)).min(BigDecimal.valueOf(3600));
    return Duration.ofNanos(seconds.movePointRight(9).longValueExact());
  }

  private static Failure problem(FailureKind kind, String message) {
    return new Failure(kind, "gemini", "generateContent", message);
  }

  private static QueryAttempt<GenerateContentResponse> failed(
      String branch, FailureKind kind, String message, Receipt receipt) {
    return QueryAttempt.branch(branch, EMPTY, receipt, problem(kind, message));
  }
}
