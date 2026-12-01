// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome.Disposition;
import io.superdurable.dexconnectors.sdk.textgen.Usage;

import java.io.EOFException;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Decodes Responses API results before portable branch selection and credential checks. */
public final class ResponsesDecoder {
    private static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

    private ResponsesDecoder() {}

    /** Provider fields decoded from a JSON response or terminal stream event. */
    public static final class Result {
        /**
         * Non-reasoning output, including the delta fallback for a terminal event without message
         * content.
         */
        public final String text;

        /** Provider model echo. */
        public final String servedModel;

        /** Provider response identifier. */
        public final String responseId;

        /** Response status or the incomplete-details reason. */
        public final String providerFinishReason;

        /** Whether the provider included a refusal part. */
        public final boolean isRefusal;

        /** Reported usage counts before validation. */
        public final Usage usage;

        private Result(
                String text, String model, String id, String reason, boolean refusal, Usage usage) {
            this.text = text;
            servedModel = model;
            responseId = id;
            providerFinishReason = reason;
            isRefusal = refusal;
            this.usage = usage;
        }
    }

    /** Provider-reported failure containing safe classification tokens. */
    public static final class ReportedException extends IOException {
        private static final long serialVersionUID = 1L;

        /** Error tokens selected from the provider envelope. */
        public final List<String> errorTokens;

        private ReportedException(byte[] body, String... paths) {
            super("Provider reported a Responses error");
            errorTokens = ProviderHttp.readErrorTokens(body, Arrays.asList(paths));
        }
    }

    /** Receives text deltas as they arrive on the response stream. */
    @FunctionalInterface
    public interface DeltaWriter {
        /** Accept a delta or propagate the failure to the streaming caller. */
        void write(String delta) throws IOException;
    }

    /**
     * Decode a complete Responses object, including error objects returned with successful HTTP
     * status.
     */
    public static Result decodeBody(byte[] body) throws IOException {
        JsonNode node = parse(body);
        Result output = decodeOutput(node, "");
        if (node.hasNonNull("error"))
            throw new ReportedException(body, "/error/type", "/error/code");
        return output;
    }

    /** Consume events through the terminal response and forward each text delta in order. */
    public static Result decodeStream(ServerSentEventReader reader, DeltaWriter writer)
            throws IOException {
        StringBuilder text = new StringBuilder();
        for (ServerSentEventReader.Event event = reader.readEvent();
                event != null;
                event = reader.readEvent()) {
            byte[] data = event.data.getBytes(StandardCharsets.UTF_8);
            JsonNode envelope = parse(data);
            switch (string(envelope.path("type"))) {
                case "response.output_text.delta":
                    String delta = string(envelope.path("delta"));
                    writer.write(delta);
                    text.append(delta);
                    break;
                case "response.completed":
                case "response.incomplete":
                    return decodeOutput(envelope.path("response"), text.toString());
                case "response.failed":
                    throw new ReportedException(data, "/response/error/code");
                case "error":
                    throw new ReportedException(data, "/code", "/error/type", "/error/code");
                default:
                    break;
            }
        }
        throw new EOFException("Responses stream ended before its terminal event");
    }

    private static JsonNode parse(byte[] body) throws IOException {
        JsonNode node;
        try {
            node = JSON.readTree(body);
        } catch (IOException e) {
            throw invalid();
        }
        if (node == null || node.isMissingNode()) throw invalid();
        return object(node);
    }

    private static Result decodeOutput(JsonNode node, String fallback) throws IOException {
        object(node);
        JsonNode usage = object(node.path("usage"));
        JsonNode input = object(usage.path("input_tokens_details")),
                output = object(usage.path("output_tokens_details"));
        String reason = string(object(node.path("incomplete_details")).path("reason"));
        String status = string(node.path("status"));
        boolean hasContent = false, refusal = false;
        StringBuilder text = new StringBuilder();
        for (JsonNode item : array(node.path("output"))) {
            object(item);
            boolean reasoning = "reasoning".equals(string(item.path("type")));
            for (JsonNode part : array(item.path("content"))) {
                object(part);
                String partType = string(part.path("type")), partText = string(part.path("text"));
                string(part.path("refusal"));
                if (reasoning) continue;
                if ("output_text".equals(partType)) {
                    text.append(partText);
                    hasContent = true;
                }
                if ("refusal".equals(partType)) {
                    refusal = true;
                    hasContent = true;
                }
            }
        }
        return new Result(
                hasContent ? text.toString() : fallback,
                string(node.path("model")),
                string(node.path("id")),
                "incomplete".equals(status) && !reason.isEmpty() ? reason : status,
                refusal,
                new Usage(
                        count(usage.path("input_tokens")),
                        count(input.path("cached_tokens")),
                        count(usage.path("output_tokens")),
                        count(output.path("reasoning_tokens")),
                        count(usage.path("total_tokens"))));
    }

    private static IOException invalid() {
        return new IOException("Invalid Responses payload");
    }

    private static boolean absent(JsonNode value) {
        return value.isNull() || value.isMissingNode();
    }

    private static JsonNode object(JsonNode value) throws IOException {
        if (!absent(value) && !value.isObject()) throw invalid();
        return value;
    }

    private static JsonNode array(JsonNode value) throws IOException {
        if (!absent(value) && !value.isArray()) throw invalid();
        return value;
    }

    private static String string(JsonNode value) throws IOException {
        if (absent(value)) return "";
        if (!value.isTextual()) throw invalid();
        return value.textValue();
    }

    private static long count(JsonNode value) throws IOException {
        if (absent(value)) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong()) throw invalid();
        return value.longValue();
    }

    /**
     * Classify a non-success HTTP status, or a reported error inside a successful response when
     * status is null.
     */
    public static ErrorOutcome classifyError(Integer status, Collection<String> tokens) {
        if (Integer.valueOf(429).equals(status)
                && !Collections.disjoint(
                        tokens,
                        Arrays.asList(
                                "insufficient_quota",
                                "credit_balance_exhausted",
                                "organization_spend_limit_exceeded",
                                "project_spend_limit_exceeded",
                                "organization_usage_limit_exceeded")))
            return new ErrorOutcome(Disposition.PROVIDER_REJECTED, FailureKind.QUOTA_EXHAUSTED);
        if (!Collections.disjoint(
                tokens,
                Arrays.asList("misalignment_policy_violation", "bio_policy", "cyber_policy")))
            return new ErrorOutcome(Disposition.BLOCKED, FailureKind.PROVIDER_REJECTION);
        if (Integer.valueOf(501).equals(status)) return ErrorOutcome.fromHttpStatus(status);
        if (tokens.contains("server_error"))
            return new ErrorOutcome(Disposition.RETRY, FailureKind.AVAILABILITY);
        if (tokens.contains("rate_limit_exceeded"))
            return new ErrorOutcome(Disposition.RETRY, FailureKind.RATE_LIMIT);
        return status == null
                ? new ErrorOutcome(Disposition.INVALID_RESPONSE, FailureKind.PROTOCOL)
                : ErrorOutcome.fromHttpStatus(status);
    }
}
