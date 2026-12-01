// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static io.superdurable.dexconnectors.llm.ProviderJson.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.ServerSentEventReader;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome.Disposition;
import io.superdurable.dexconnectors.sdk.textgen.Usage;

import java.io.EOFException;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Decodes Messages envelopes and indexed text streams from Claude and compatible gateways. */
public final class MessagesDecoder {
    private MessagesDecoder() {}

    private static final class Message {
        final String id;
        final String model;
        String stopReason = "";
        final StringBuilder text = new StringBuilder();
        long input, created, cached, output, thinking;

        Message(JsonNode message) throws IOException {
            id = string(message.path("id"));
            model = string(message.path("model"));
            mergeUsage(message.path("usage"));
        }

        void mergeUsage(JsonNode usage) throws IOException {
            object(usage);
            input = updated(usage, "input_tokens", input);
            created = updated(usage, "cache_creation_input_tokens", created);
            cached = updated(usage, "cache_read_input_tokens", cached);
            output = updated(usage, "output_tokens", output);
            thinking =
                    updated(
                            object(usage.path("output_tokens_details")),
                            "thinking_tokens",
                            thinking);
        }

        long updated(JsonNode node, String field, long prior) throws IOException {
            return node.hasNonNull(field) ? count(node.path(field)) : prior;
        }

        ResponsesDecoder.Result finish() throws IOException {
            if (input < 0 || created < 0 || cached < 0 || output < 0 || thinking < 0)
                throw invalid();
            try {
                long prompt = Math.addExact(Math.addExact(input, created), cached);
                Usage usage =
                        new Usage(prompt, cached, output, thinking, Math.addExact(prompt, output));
                return new ResponsesDecoder.Result(
                        text.toString(),
                        model,
                        id,
                        stopReason,
                        "refusal".equals(stopReason),
                        usage);
            } catch (ArithmeticException overflow) {
                throw invalid();
            }
        }
    }

    private static ResponsesDecoder.ReportedException reported(byte[] body) {
        return new ResponsesDecoder.ReportedException(
                body, "/error/type", "/error/details/error_code");
    }

    /** Decode a whole message, excluding thinking blocks from the application text. */
    public static ResponsesDecoder.Result decodeBody(byte[] body) throws IOException {
        JsonNode node = parse(body);
        String kind = string(node.path("type"));
        if ("error".equals(kind)) throw reported(body);
        if (!"message".equals(kind)) throw invalid();
        Message message = new Message(node);
        message.stopReason = string(node.path("stop_reason"));
        for (JsonNode block : array(node.path("content"))) {
            object(block);
            String part = string(block.path("text"));
            string(block.path("thinking"));
            if ("text".equals(string(block.path("type")))) message.text.append(part);
        }
        return message.finish();
    }

    /** Read through message_stop, forwarding each visible text delta in arrival order. */
    public static ResponsesDecoder.Result decodeStream(
            ServerSentEventReader reader, ResponsesDecoder.DeltaWriter writer) throws IOException {
        Message message = null;
        Map<Long, String> blocks = new HashMap<>();
        for (ServerSentEventReader.Event event = reader.readEvent();
                event != null;
                event = reader.readEvent()) {
            byte[] data = event.data.getBytes(StandardCharsets.UTF_8);
            JsonNode node = parse(data);
            String kind = string(node.path("type"));
            if ("error".equals(event.eventType) || "error".equals(kind)) throw reported(data);
            if ("message_start".equals(kind)) {
                if (message != null || !node.path("message").isObject()) throw invalid();
                message = new Message(node.path("message"));
                continue;
            }
            switch (kind) {
                case "content_block_start":
                case "content_block_stop":
                case "content_block_delta":
                case "message_delta":
                case "message_stop":
                    break;
                default:
                    continue;
            }
            if (message == null) throw invalid();
            String visible = "";
            switch (kind) {
                case "message_stop":
                    return message.finish();
                case "content_block_start":
                    JsonNode block = object(node.path("content_block"));
                    if (absent(block) || !node.hasNonNull("index")) throw invalid();
                    String blockType = string(block.path("type"));
                    blocks.put(count(node.path("index")), blockType);
                    if ("text".equals(blockType)) visible = string(block.path("text"));
                    break;
                case "content_block_delta":
                    JsonNode delta = object(node.path("delta"));
                    if (delta.isMissingNode()) throw invalid();
                    String deltaType = string(delta.path("type"));
                    if ("text_delta".equals(deltaType) || "thinking_delta".equals(deltaType)) {
                        String expected = deltaType.equals("text_delta") ? "text" : "thinking";
                        if (!node.hasNonNull("index")
                                || !expected.equals(blocks.get(count(node.path("index")))))
                            throw invalid();
                        if ("text".equals(expected)) visible = string(delta.path("text"));
                    }
                    break;
                case "message_delta":
                    JsonNode update = object(node.path("delta"));
                    if (update.isMissingNode()) throw invalid();
                    String reason = string(update.path("stop_reason"));
                    if (!reason.isEmpty()) message.stopReason = reason;
                    message.mergeUsage(node.path("usage"));
                    break;
                default:
                    break;
            }
            if (!visible.isEmpty()) {
                writer.write(visible);
                message.text.append(visible);
            }
        }
        throw new EOFException("Messages stream ended before message_stop");
    }

    /** Classify a Messages HTTP status or a reported stream error from sanitized error tokens. */
    public static ErrorOutcome classifyError(Integer status, Collection<String> tokens) {
        if (tokens.contains("enforced_spend_limit_reached") || tokens.contains("billing_error"))
            return new ErrorOutcome(Disposition.PROVIDER_REJECTED, FailureKind.QUOTA_EXHAUSTED);
        if (Integer.valueOf(501).equals(status)) return ErrorOutcome.fromHttpStatus(status);
        if (!Collections.disjoint(
                tokens, Arrays.asList("overloaded_error", "api_error", "timeout_error")))
            return new ErrorOutcome(Disposition.RETRY, FailureKind.AVAILABILITY);
        if (tokens.contains("rate_limit_error"))
            return new ErrorOutcome(Disposition.RETRY, FailureKind.RATE_LIMIT);
        return status == null
                ? new ErrorOutcome(Disposition.INVALID_RESPONSE, FailureKind.PROTOCOL)
                : ErrorOutcome.fromHttpStatus(status);
    }
}
