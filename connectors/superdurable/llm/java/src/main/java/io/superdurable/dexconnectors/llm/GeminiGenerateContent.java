// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static io.superdurable.dexconnectors.llm.ProviderJson.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.io.IOException;
import java.time.Duration;
import java.util.*;

/** Encodes and decodes Gemini's non-streaming generateContent protocol. */
public final class GeminiGenerateContent {
    private GeminiGenerateContent() {}

    private static final String[] ERROR_PATHS = {
        "/error/status",
        "/error/details/0/reason",
        "/error/details/1/reason",
        "/error/details/2/reason",
        "/0/error/status",
        "/0/error/details/0/reason",
        "/0/error/details/1/reason",
        "/0/error/details/2/reason"
    };

    static ObjectNode encode(TextGenerationRequest input, String model) {
        input.validatePortableRequest();
        ObjectNode body = JsonNodeFactory.instance.objectNode();
        ArrayNode contents = body.putArray("contents");
        for (Message turn : input.messages)
            contents.addObject()
                    .put("role", turn.role.equals("assistant") ? "model" : "user")
                    .putArray("parts")
                    .addObject()
                    .put("text", turn.text);
        if (!input.instructions.isEmpty())
            body.putObject("systemInstruction")
                    .putArray("parts")
                    .addObject()
                    .put("text", input.instructions);
        ObjectNode config = JsonNodeFactory.instance.objectNode();
        if (input.maxOutputTokens > 0) config.put("maxOutputTokens", input.maxOutputTokens);
        if (input.temperature != null) {
            if (!(input.temperature >= 0 && input.temperature <= 2))
                throw new IllegalArgumentException(
                        "temperature is unsupported for the selected model");
            if (input.temperature == Math.rint(input.temperature))
                config.put("temperature", input.temperature.intValue());
            else config.put("temperature", input.temperature);
        }
        if (!input.reasoningEffort.isEmpty()) {
            boolean restricted =
                    (model.startsWith("gemini-3.7-flash")
                                            || model.startsWith("gemini-3.8-flash")
                                            || model.startsWith("gemini-3-pro")
                                            || model.startsWith("gemini-3.1-pro"))
                                    && !model.contains("-lite")
                            || model.equals("gemini-flash-latest")
                            || model.equals("gemini-pro-latest");
            if (model.startsWith("gemini-1.")
                    || model.startsWith("gemini-2.")
                    || !(Arrays.asList("low", "medium", "high").contains(input.reasoningEffort)
                            || !restricted && input.reasoningEffort.equals("minimal")))
                throw new IllegalArgumentException("model does not accept this reasoning effort");
            config.putObject("thinkingConfig")
                    .put("thinkingLevel", input.reasoningEffort.toUpperCase(Locale.ROOT));
        }
        if (input.structuredOutput != null) {
            StructuredOutput output = input.structuredOutput;
            ObjectNode schema = output.schema.deepCopy();
            SchemaConstraints.transformKeywords(
                    schema, Arrays.asList("format", "maxLength", "minLength"), false);
            if (!output.description.isEmpty()) {
                String prior = schema.path("description").asText("");
                schema.put(
                        "description",
                        output.description + (prior.isEmpty() ? "" : "\n\n" + prior));
            }
            config.put("responseMimeType", "application/json").set("responseJsonSchema", schema);
        }
        if (!config.isEmpty()) body.set("generationConfig", config);
        return body;
    }

    private static String promptReason(String reason) {
        if (Arrays.asList("SAFETY", "OTHER", "BLOCKLIST", "PROHIBITED_CONTENT", "IMAGE_SAFETY")
                .contains(reason)) return "blockReason:" + reason;
        return reason.matches("[A-Z][A-Z0-9_]{0,63}") ? "blockReason:UNDOCUMENTED" : "";
    }

    /**
     * Decode candidate zero, omitting thought text and honoring a prompt block before any
     * candidate.
     */
    public static ResponsesDecoder.Result decodeBody(byte[] body) throws IOException {
        JsonNode node = parse(body), usage = object(node.path("usageMetadata"));
        String block = string(object(node.path("promptFeedback")).path("blockReason"));
        String reason = "";
        StringBuilder text = new StringBuilder();
        int index = 0;
        for (JsonNode candidate : array(node.path("candidates"))) {
            object(candidate);
            String finish = string(candidate.path("finishReason"));
            if (index == 0) reason = finish;
            for (JsonNode part : array(object(candidate.path("content")).path("parts"))) {
                object(part);
                String value = string(part.path("text"));
                JsonNode thought = part.path("thought");
                if (!absent(thought) && !thought.isBoolean()) throw invalid();
                if (index == 0 && !thought.asBoolean(false)) text.append(value);
            }
            index++;
        }
        if (!block.isEmpty() && !block.equals("BLOCK_REASON_UNSPECIFIED")) {
            reason = promptReason(block);
            text.setLength(0);
        }
        long thinking = count(usage.path("thoughtsTokenCount"));
        long output;
        try {
            output = Math.addExact(count(usage.path("candidatesTokenCount")), thinking);
        } catch (ArithmeticException overflow) {
            throw invalid();
        }
        Usage counts =
                new Usage(
                        count(usage.path("promptTokenCount")),
                        count(usage.path("cachedContentTokenCount")),
                        output,
                        thinking,
                        count(usage.path("totalTokenCount")));
        ResponsesDecoder.Result decoded =
                new ResponsesDecoder.Result(
                        text.toString(),
                        string(node.path("modelVersion")),
                        string(node.path("responseId")),
                        reason,
                        false,
                        counts);
        if (node.hasNonNull("error"))
            throw new ResponsesDecoder.ReportedException(body, ERROR_PATHS);
        return decoded;
    }

    /**
     * Read sanitized status and reason tokens from a Google RPC error or its array-wrapped form.
     */
    public static List<String> errorTokens(byte[] body) {
        return ProviderHttp.readErrorTokens(body, Arrays.asList(ERROR_PATHS));
    }

    /** Classify a Google HTTP error or a reported error when status is null. */
    public static ErrorOutcome classifyError(Integer status, Collection<String> tokens) {
        if (Integer.valueOf(400).equals(status) && tokens.contains("API_KEY_INVALID"))
            return new ErrorOutcome(
                    ErrorOutcome.Disposition.PROVIDER_REJECTED, FailureKind.AUTHENTICATION);
        return status == null
                ? new ErrorOutcome(ErrorOutcome.Disposition.INVALID_RESPONSE, FailureKind.PROTOCOL)
                : ErrorOutcome.fromHttpStatus(status);
    }

    private static final ObjectMapper ERRORS =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

    /**
     * Read the last Google RPC RetryInfo delay, capped at one hour. Malformed delays return zero.
     */
    public static Duration retryDelay(byte[] body) {
        try {
            JsonNode envelope = ERRORS.readTree(body);
            if (envelope == null) return Duration.ZERO;
            if (envelope.isArray()) envelope = envelope.path(0);
            JsonNode details = array(envelope.path("error").path("details"));
            Duration delay = Duration.ZERO;
            for (JsonNode detail : details) {
                object(detail);
                String type = string(detail.path("@type")),
                        duration = string(detail.path("retryDelay"));
                if (type.equals("type.googleapis.com/google.rpc.RetryInfo"))
                    delay = protoDelay(duration);
            }
            return delay;
        } catch (IOException malformed) {
            return Duration.ZERO;
        }
    }

    private static Duration protoDelay(String value) {
        if (!value.matches("[0-9]{1,10}(\\.[0-9]{1,9})?s")) return Duration.ZERO;
        try {
            long nanos =
                    new java.math.BigDecimal(value.substring(0, value.length() - 1))
                            .movePointRight(9)
                            .longValueExact();
            return Duration.ofNanos(Math.min(nanos, Duration.ofHours(1).toNanos()));
        } catch (ArithmeticException overflow) {
            return Duration.ZERO;
        }
    }

    /**
     * Maps a candidate finish reason or a prompt block token. Unknown candidate reasons return
     * empty.
     */
    public static Optional<String> finishReason(String providerReason) {
        switch (providerReason) {
            case "STOP":
                return Optional.of("stop");
            case "MAX_TOKENS":
                return Optional.of("length");
            case "SAFETY":
            case "RECITATION":
            case "LANGUAGE":
            case "BLOCKLIST":
            case "PROHIBITED_CONTENT":
            case "SPII":
            case "IMAGE_SAFETY":
            case "IMAGE_PROHIBITED_CONTENT":
            case "IMAGE_RECITATION":
            case "IMAGE_OTHER":
            case "ESCALATION":
            case "PUP_LIMITED_DISABLED":
            case "blockReason:SAFETY":
            case "blockReason:OTHER":
            case "blockReason:BLOCKLIST":
            case "blockReason:PROHIBITED_CONTENT":
            case "blockReason:IMAGE_SAFETY":
            case "blockReason:UNDOCUMENTED":
                return Optional.of("contentPolicy");
            default:
                return Optional.empty();
        }
    }
}
