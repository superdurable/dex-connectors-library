// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static io.superdurable.dexconnectors.llm.ProviderJson.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.providerhttp.ServerSentEventReader;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Encodes generic Chat Completions gateway requests and decodes provider completions. */
public final class ChatCompletions {
    private ChatCompletions() {}

    /**
     * Build a streaming chat request with system-role instructions and optional JSON object output.
     */
    public static ObjectNode encode(TextGenerationRequest input, String connectionModel) {
        return encode(input, connectionModel, ChatProvider.GATEWAY);
    }

    /** Encode a request with the named provider's model, sampling and schema rules. */
    public static ObjectNode encode(
            TextGenerationRequest input, String connectionModel, ChatProvider provider) {
        input.validatePortableRequest();
        String model = ModelIdRule.BODY.resolve(input.model, connectionModel);
        ChatProvider.Settings settings = provider.settings(model);
        if (!input.reasoningEffort.isEmpty() && !settings.efforts.contains(input.reasoningEffort))
            throw new IllegalArgumentException("model does not accept this reasoning effort");
        ObjectNode body =
                JsonNodeFactory.instance.objectNode().put("model", model).put("stream", true);
        if (!input.reasoningEffort.isEmpty()) body.put("reasoning_effort", input.reasoningEffort);
        if (provider == ChatProvider.META
                || provider == ChatProvider.QWEN
                || provider == ChatProvider.KIMI
                || provider == ChatProvider.XAI)
            body.putObject("stream_options").put("include_usage", true);
        String instructions = input.instructions;
        if (input.structuredOutput != null) {
            if (provider == ChatProvider.META
                    || provider == ChatProvider.MISTRAL
                    || provider == ChatProvider.KIMI
                    || provider == ChatProvider.XAI) {
                StructuredOutput output = input.structuredOutput;
                ObjectNode schema = output.schema.deepCopy();
                if (provider == ChatProvider.KIMI)
                    SchemaConstraints.transformSchema(schema, true, true);
                ObjectNode format =
                        body.putObject("response_format")
                                .put("type", "json_schema")
                                .putObject("json_schema");
                format.put("name", output.name).put("strict", true).set("schema", schema);
                if (!output.description.isEmpty()) format.put("description", output.description);
            } else {
                instructions =
                        SchemaConstraints.withJsonInstruction(instructions, input.structuredOutput);
                body.putObject("response_format").put("type", "json_object");
            }
        }
        ArrayNode messages = body.putArray("messages");
        if (!instructions.isEmpty())
            messages.addObject()
                    .put("role", provider == ChatProvider.META ? "developer" : "system")
                    .put("content", instructions);
        for (Message turn : input.messages)
            messages.addObject().put("role", turn.role).put("content", turn.text);
        if (input.maxOutputTokens > 0) body.put(settings.tokenField, input.maxOutputTokens);
        if (input.temperature != null) {
            if (!(provider.maximumTemperature != null
                    && input.temperature >= 0
                    && input.temperature <= provider.maximumTemperature))
                throw new IllegalArgumentException(
                        "temperature is unsupported for the selected model");
            if (input.temperature == Math.rint(input.temperature))
                body.put("temperature", input.temperature.intValue());
            else body.put("temperature", input.temperature);
        }
        return body;
    }

    private static long tokenCount(JsonNode node) throws IOException {
        if (absent(node)) return 0;
        if (!node.isNumber() && !node.isTextual()) throw invalid();
        String number = node.asText();
        if (node.isTextual() && !number.matches("-?(0|[1-9][0-9]*)(\\.[0-9]+)?([eE][+-]?[0-9]+)?"))
            throw invalid();
        try {
            return Long.parseLong(number);
        } catch (NumberFormatException ignored) {
            try {
                double value = Double.parseDouble(number);
                if (!Double.isFinite(value)
                        || Math.rint(value) != value
                        || Math.abs(value) >= (double) Long.MAX_VALUE) throw invalid();
                return (long) value;
            } catch (NumberFormatException malformed) {
                throw invalid();
            }
        }
    }

    private static Usage usage(JsonNode value) throws IOException {
        object(value);
        return new Usage(
                tokenCount(value.path("prompt_tokens")),
                tokenCount(object(value.path("prompt_tokens_details")).path("cached_tokens")),
                tokenCount(value.path("completion_tokens")),
                tokenCount(
                        object(value.path("completion_tokens_details")).path("reasoning_tokens")),
                tokenCount(value.path("total_tokens")));
    }

    private static final class Completion {
        String id = "", model = "", reason = "";
        boolean refusal;
        Usage counts = new Usage(0, 0, 0, 0, 0);
        final StringBuilder text = new StringBuilder();

        void apply(byte[] data, ResponsesDecoder.DeltaWriter writer, String[] errorPaths)
                throws IOException {
            JsonNode chunk = parse(data);
            String chunkId = string(chunk.path("id")), chunkModel = string(chunk.path("model"));
            if (id.isEmpty()) id = chunkId;
            if (model.isEmpty()) model = chunkModel;
            if (chunk.hasNonNull("usage")) counts = usage(chunk.path("usage"));
            JsonNode selected = null;
            for (JsonNode choice : array(chunk.path("choices"))) {
                object(choice);
                long index = count(choice.path("index"));
                string(choice.path("finish_reason"));
                for (String name : Arrays.asList("message", "delta")) {
                    JsonNode delta = object(choice.path(name));
                    string(delta.path("reasoning_content"));
                    string(delta.path("refusal"));
                }
                if (index == 0 && selected == null) selected = choice;
            }
            if (chunk.hasNonNull("error"))
                throw new ResponsesDecoder.ReportedException(data, errorPaths);
            if (selected == null) {
                if (writer == null) throw invalid();
                return;
            }
            JsonNode delta = selected.path(writer == null ? "message" : "delta");
            refusal |= !string(delta.path("refusal")).isEmpty();
            JsonNode content = delta.path("content");
            List<String> parts = new ArrayList<>();
            if (content.isTextual()) parts.add(content.textValue());
            else
                for (JsonNode part : array(content)) {
                    object(part);
                    String partText = string(part.path("text"));
                    if ("text".equals(string(part.path("type")))) parts.add(partText);
                }
            for (String part : parts)
                if (!part.isEmpty()) {
                    if (writer != null) writer.write(part);
                    text.append(part);
                }
            String finish = string(selected.path("finish_reason"));
            if (!finish.isEmpty()) reason = finish;
        }

        ResponsesDecoder.Result result() {
            return new ResponsesDecoder.Result(text.toString(), model, id, reason, refusal, counts);
        }
    }

    /** Decode choice zero, keeping only sanitized tokens from the specified error paths. */
    public static ResponsesDecoder.Result decodeBody(byte[] data, String... errorPaths)
            throws IOException {
        Completion completion = new Completion();
        completion.apply(data, null, errorPaths);
        return completion.result();
    }

    /**
     * Forward visible choice-zero deltas and retain trailing usage through DONE or post-finish EOF.
     */
    public static ResponsesDecoder.Result decodeStream(
            ServerSentEventReader events, ResponsesDecoder.DeltaWriter writer, String... errorPaths)
            throws IOException {
        Objects.requireNonNull(writer);
        Completion completion = new Completion();
        for (ServerSentEventReader.Event event = events.readEvent();
                event != null;
                event = events.readEvent()) {
            if ("[DONE]".equals(event.data.trim())) {
                if (completion.reason.isEmpty()) throw invalid();
                return completion.result();
            }
            completion.apply(event.data.getBytes(StandardCharsets.UTF_8), writer, errorPaths);
        }
        if (completion.reason.isEmpty())
            throw new EOFException("chat stream ended before its finish reason");
        return completion.result();
    }
}
