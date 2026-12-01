// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.textgen.*;

import java.util.*;

/** Encodes validated portable requests for the Responses protocol. */
public final class ResponsesRequest {
    private ResponsesRequest() {}

    private enum Temperature {
        Range,
        Never,
        RequiresNone,
        DefaultOrNone
    }

    private static final class Family {
        final List<String> efforts;
        final Temperature temperature;
        final boolean streams;

        Family(String efforts, Temperature temperature, boolean streams) {
            this.efforts = Arrays.asList(efforts.split(" "));
            this.temperature = temperature;
            this.streams = streams;
        }
    }

    private static Family family(String model) {
        String base = model.replaceFirst("-[0-9]{4}-[0-9]{2}-[0-9]{2}$", "");
        switch (base) {
            case "gpt-6-astra":
                return new Family("low medium high xhigh max", Temperature.Never, true);
            case "gpt-6-sol":
            case "gpt-6-luna":
                return new Family("none low medium high xhigh max", Temperature.RequiresNone, true);
            case "gpt-5.6-sol":
            case "gpt-5.6-terra":
            case "gpt-5.6-luna":
                return new Family("none low medium high xhigh max", Temperature.Range, true);
            case "gpt-5.5-pro":
                return new Family("medium high xhigh", Temperature.Range, false);
            case "gpt-5.5":
                return new Family("none low medium high xhigh", Temperature.Range, true);
            case "gpt-5.2-pro":
            case "gpt-5.4-pro":
                return new Family("medium high xhigh", Temperature.Range, true);
            case "gpt-5.2-codex":
            case "gpt-5.3-codex":
                return new Family("low medium high xhigh", Temperature.Range, true);
            case "gpt-5.2":
            case "gpt-5.4":
            case "gpt-5.4-mini":
            case "gpt-5.4-nano":
                return new Family("none low medium high xhigh", Temperature.DefaultOrNone, true);
            case "gpt-5.1":
                return new Family("none low medium high", Temperature.Range, true);
            case "gpt-5-pro":
                return new Family("high", Temperature.Range, true);
            case "gpt-5-mini":
            case "gpt-5-nano":
            case "gpt-5":
                return new Family("minimal low medium high", Temperature.Range, true);
            case "o1-pro":
            case "o3-pro":
                return new Family(
                        "none minimal low medium high xhigh max", Temperature.Range, false);

            default:
                return new Family(
                        "none minimal low medium high xhigh max", Temperature.Range, true);
        }
    }

    /** Build a request that disables provider storage and applies model-specific limits. */
    public static ObjectNode encode(TextGenerationRequest request, String connectionModel) {
        request.validatePortableRequest();
        String model = ModelIdRule.BODY.resolve(request.model, connectionModel);
        Family family = family(model);
        String effort = request.reasoningEffort;
        if (!effort.isEmpty() && !family.efforts.contains(effort))
            throw new IllegalArgumentException("model does not accept this reasoning effort");
        ObjectNode body =
                JsonNodeFactory.instance.objectNode().put("model", model).put("store", false);
        ArrayNode messages = body.putArray("input");
        for (Message turn : request.messages)
            messages.addObject().put("role", turn.role).put("content", turn.text);
        if (family.streams) body.put("stream", true);
        if (!request.instructions.isEmpty()) body.put("instructions", request.instructions);
        if (request.maxOutputTokens != 0) body.put("max_output_tokens", request.maxOutputTokens);
        if (request.temperature != null) {
            boolean allowed;
            switch (family.temperature) {
                case Never:
                    allowed = false;
                    break;
                case RequiresNone:
                    allowed = "none".equals(effort);
                    break;
                case DefaultOrNone:
                    allowed = effort.isEmpty() || "none".equals(effort);
                    break;
                default:
                    allowed = true;
            }
            if (!allowed || !(request.temperature >= 0 && request.temperature <= 2))
                throw new IllegalArgumentException(
                        "temperature is unsupported for the selected model and reasoning effort");
            body.put("temperature", request.temperature);
        }
        if (!effort.isEmpty()) body.putObject("reasoning").put("effort", effort);
        if (request.structuredOutput != null) {
            StructuredOutput output = request.structuredOutput;
            ObjectNode schema = output.schema.deepCopy();
            if (model.startsWith("ft:") && model.length() > 3) describeConstraints(schema);
            ObjectNode format =
                    body.putObject("text")
                            .putObject("format")
                            .put("type", "json_schema")
                            .put("name", output.name)
                            .put("strict", true);
            format.set("schema", schema);
            if (!output.description.isEmpty()) format.put("description", output.description);
        }
        return body;
    }

    private static void describeConstraints(ObjectNode schema) {
        List<String> notes = new ArrayList<>();
        for (String keyword :
                Arrays.asList(
                        "format",
                        "maxItems",
                        "maxLength",
                        "maximum",
                        "minItems",
                        "minLength",
                        "minimum")) {
            JsonNode value = schema.remove(keyword);
            if (value != null) notes.add(keyword + ": " + value.toString());
        }
        if (!notes.isEmpty()) {
            String description = schema.path("description").asText("");
            schema.put(
                    "description",
                    (description.isEmpty() ? "" : description + " ")
                            + "("
                            + String.join(", ", notes)
                            + ")");
        }
        for (JsonNode child : schema.path("properties")) describeConstraints((ObjectNode) child);
        if (schema.has("items")) describeConstraints((ObjectNode) schema.get("items"));
    }
}
