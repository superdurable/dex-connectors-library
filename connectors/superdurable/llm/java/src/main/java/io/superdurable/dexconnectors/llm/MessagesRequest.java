// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.textgen.Message;
import io.superdurable.dexconnectors.sdk.textgen.ModelIdRule;
import io.superdurable.dexconnectors.sdk.textgen.StructuredOutput;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import java.util.Objects;

/** Encodes Anthropic Messages requests for Claude and compatible gateways. */
public final class MessagesRequest {
    private MessagesRequest() {}

    /** Selects the capabilities accepted by the configured Messages endpoint. */
    public enum Provider {
        /** Claude API with model-specific settings and native schema support. */
        ANTHROPIC,
        /** Compatible gateway using system instructions for structured output. */
        COMPATIBLE
    }

    private static final class ModelSettings {
        final double minimumTemperature;
        final List<String> efforts;

        ModelSettings(double minimumTemperature, String... efforts) {
            this.minimumTemperature = minimumTemperature;
            this.efforts = Arrays.asList(efforts);
        }
    }

    private static ModelSettings settings(String model, Provider provider) {
        if (provider == Provider.COMPATIBLE) return new ModelSettings(0);
        if (model.equals("claude-opus-4-6") || model.equals("claude-sonnet-4-6"))
            return new ModelSettings(0, "low", "medium", "high", "max");
        if (model.equals("claude-mythos-preview"))
            return new ModelSettings(1, "low", "medium", "high", "max");
        if (model.matches("claude-opus-4-5(-[0-9]{8})?"))
            return new ModelSettings(0, "low", "medium", "high");
        if (model.matches("claude-(sonnet|haiku)-4-5(-[0-9]{8})?")) return new ModelSettings(0);
        return new ModelSettings(1, "low", "medium", "high", "xhigh", "max");
    }

    /** Builds a streaming request, applying provider-specific model and structured output rules. */
    public static ObjectNode encode(
            TextGenerationRequest request, String connectionModel, Provider provider) {
        Objects.requireNonNull(provider);
        request.validatePortableRequest();
        String model = ModelIdRule.BODY.resolve(request.model, connectionModel);
        ModelSettings settings = settings(model, provider);
        ObjectNode body = JsonNodeFactory.instance.objectNode();
        body.put("model", model)
                .put("stream", true)
                .put("max_tokens", request.maxOutputTokens == 0 ? 16000 : request.maxOutputTokens);
        ArrayNode messages = body.putArray("messages");
        for (Message message : request.messages)
            messages.addObject().put("role", message.role).put("content", message.text);
        if (request.temperature != null) {
            if (!(request.temperature >= settings.minimumTemperature && request.temperature <= 1))
                throw new IllegalArgumentException(
                        "temperature is unsupported for the selected model");
            body.put("temperature", request.temperature);
        }
        ObjectNode config = JsonNodeFactory.instance.objectNode();
        if (!request.reasoningEffort.isEmpty()) {
            if (!settings.efforts.contains(request.reasoningEffort))
                throw new IllegalArgumentException("model does not accept this reasoning effort");
            config.put("effort", request.reasoningEffort);
        }
        String instructions = request.instructions;
        StructuredOutput output = request.structuredOutput;
        if (output != null) {
            if (provider == Provider.COMPATIBLE) {
                if (!instructions.isEmpty()) instructions += "\n\n";
                instructions +=
                        "Respond with only one JSON object, without Markdown code fences, that"
                            + " matches the JSON Schema named \""
                                + output.name
                                + "\""
                                + (output.description.isEmpty()
                                        ? ""
                                        : " (" + output.description + ")")
                                + ":\n"
                                + new String(
                                        GoCompatibleJson.encodeSchemaValue(output.schema),
                                        StandardCharsets.UTF_8);
            } else {
                ObjectNode schema = output.schema.deepCopy();
                SchemaConstraints.describeConstraints(schema, false);
                if (!output.description.isEmpty()
                        && schema.path("description").asText("").isEmpty())
                    schema.put("description", output.description);
                config.putObject("format").put("type", "json_schema").set("schema", schema);
            }
        }
        if (!instructions.isEmpty()) body.put("system", instructions);
        if (!config.isEmpty()) body.set("output_config", config);
        return body;
    }
}
