// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.ResourceCreationModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;

import java.util.List;

final class ResourceCreationDetails {
    private ResourceCreationDetails() {}

    static boolean matchesTemplate(JsonNode row, CreateTemplateInput input) {
        String html = text(field(row, "html")),
                body = text(field(row, "text")),
                sender = text(field(row, "from")),
                subject = text(field(row, "subject"));
        List<String> reply = records(field(row, "reply_to"), false, ResendClient::text);
        List<TemplateVariable> vars =
                records(
                        field(row, "variables"),
                        false,
                        item -> {
                            JsonNode v = object(item);
                            return new TemplateVariable(
                                    text(field(v, "key")),
                                    text(field(v, "type")),
                                    field(v, "fallback_value"));
                        });
        if (!html.equals(input.html)
                || !body.equals(input.text)
                || !sender.equals(input.from)
                || !subject.equals(input.subject)
                || !reply.equals(input.replyTo)
                || vars.size() != input.variables.size()) return false;
        for (int i = 0; i < vars.size(); i++) {
            TemplateVariable actual = vars.get(i), expected = input.variables.get(i);
            if (!actual.key.equals(expected.key)
                    || !actual.type.equals(expected.type)
                    || !sameJSON(actual.fallbackValue, expected.fallbackValue)) return false;
        }
        return true;
    }

    static boolean matchesAutomation(JsonNode row, CreateAutomationInput input) {
        List<AutomationStep> steps =
                records(
                        field(row, "steps"),
                        false,
                        item -> {
                            JsonNode v = object(item);
                            return new AutomationStep(
                                    text(field(v, "key")),
                                    text(field(v, "type")),
                                    field(v, "config"));
                        });
        List<AutomationConnection> edges =
                records(
                        field(row, "connections"),
                        false,
                        item -> {
                            JsonNode v = object(item);
                            return new AutomationConnection(
                                    text(field(v, "from")),
                                    text(field(v, "to")),
                                    text(field(v, "type")));
                        });
        if (steps.size() != input.steps.size() || edges.size() != input.connections.size())
            return false;
        for (int i = 0; i < steps.size(); i++) {
            AutomationStep actual = steps.get(i), expected = input.steps.get(i);
            if (!actual.key.equals(expected.key)
                    || !actual.type.equals(expected.type)
                    || actual.config == null
                    || !sameJSON(actual.config, expected.config)) return false;
        }
        for (int i = 0; i < edges.size(); i++) {
            AutomationConnection actual = edges.get(i), expected = input.connections.get(i);
            if (!actual.from.equals(expected.from)
                    || !actual.to.equals(expected.to)
                    || !actual.type.equals(expected.type == null ? "" : expected.type))
                return false;
        }
        return true;
    }

    private static boolean sameJSON(JsonNode left, JsonNode right) {
        if (left == null || right == null) return left == right;
        return left.equals(
                (a, b) -> {
                    if (a.isNumber() && b.isNumber()) {
                        double value = a.doubleValue();
                        return Double.isFinite(value) && value == b.doubleValue() ? 0 : 1;
                    }
                    return a.equals(b) ? 0 : 1;
                },
                right);
    }
}
