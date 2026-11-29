// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.isBlank;

import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;

import java.nio.charset.StandardCharsets;

final class ResourceUpdateFields {
    private static final java.util.regex.Pattern SCHEDULE_TIMESTAMP =
            java.util.regex.Pattern.compile(
                    "([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))");

    private ResourceUpdateFields() {}

    private static ObjectNode selected(ObjectNode fields) {
        if (fields.isEmpty()) throw new IllegalArgumentException("no update fields selected");
        return fields;
    }

    static ObjectNode contact(UpdateContactInput input) {
        return JsonNodeFactory.instance
                .objectNode()
                .put("first_name", input.firstName)
                .put("last_name", input.lastName)
                .put("unsubscribed", input.unsubscribed);
    }

    static ObjectNode segment(UpdateSegmentInput input) {
        if (isBlank(input.name)) throw new IllegalArgumentException("invalid segment name");
        return JsonNodeFactory.instance.objectNode().put("name", input.name);
    }

    static ObjectNode topic(UpdateTopicInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.name != null) {
            if (isBlank(input.name) || input.name.getBytes(StandardCharsets.UTF_8).length > 50)
                throw new IllegalArgumentException("invalid topic name");
            fields.put("name", input.name);
        }
        if (input.description != null) {
            if (input.description.getBytes(StandardCharsets.UTF_8).length > 200)
                throw new IllegalArgumentException("invalid topic description");
            fields.put("description", input.description);
        }
        if (input.visibility != null) {
            if (!input.visibility.isEmpty()
                    && !"public".equals(input.visibility)
                    && !"private".equals(input.visibility))
                throw new IllegalArgumentException("invalid topic visibility");
            fields.put("visibility", input.visibility);
        }
        return selected(fields);
    }

    static ObjectNode inboxLabel(UpdateInboxLabelInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.name != null) {
            if (isBlank(input.name)) throw new IllegalArgumentException("invalid label name");
            fields.put("name", input.name);
        }
        if (input.color != null) {
            if (!input.color.matches("#[A-Fa-f0-9]{6}"))
                throw new IllegalArgumentException("invalid label color");
            fields.put("color", input.color);
        }
        return selected(fields);
    }

    static ObjectNode domain(UpdateDomainInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.openTracking != null) fields.put("open_tracking", input.openTracking);
        if (input.clickTracking != null) fields.put("click_tracking", input.clickTracking);
        if (input.trackingSubdomain != null) {
            if (isBlank(input.trackingSubdomain))
                throw new IllegalArgumentException("invalid tracking subdomain");
            fields.put("tracking_subdomain", input.trackingSubdomain);
        }
        if (input.tls != null) {
            if (!"enforced".equals(input.tls) && !"opportunistic".equals(input.tls))
                throw new IllegalArgumentException("invalid TLS setting");
            fields.put("tls", input.tls);
        }
        ObjectNode capabilities = JsonNodeFactory.instance.objectNode();
        putCapability(capabilities, "sending", input.sending);
        putCapability(capabilities, "receiving", input.receiving);
        if ("disabled".equals(input.sending) && "disabled".equals(input.receiving))
            throw new IllegalArgumentException("both domain capabilities are disabled");
        if (!capabilities.isEmpty()) fields.set("capabilities", capabilities);
        return selected(fields);
    }

    private static void putCapability(ObjectNode capabilities, String key, String setting) {
        if (setting == null) return;
        if (!"enabled".equals(setting) && !"disabled".equals(setting))
            throw new IllegalArgumentException("invalid domain capability");
        capabilities.put(key, setting);
    }

    static ObjectNode inbox(UpdateInboxInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.name != null) {
            if (isBlank(input.name)) throw new IllegalArgumentException("invalid inbox name");
            fields.put("name", input.name);
        }
        if (input.fromName != null) fields.put("from_name", input.fromName);
        return selected(fields);
    }

    static ObjectNode inboxAgent(UpdateInboxAgentInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if ((input.clearInstructions && input.instructions != null)
                || (input.clearTone && input.tone != null))
            throw new IllegalArgumentException("ambiguous inbox agent update");
        if (input.clearInstructions) fields.putNull("instructions");
        else if (input.instructions != null) {
            if (isBlank(input.instructions))
                throw new IllegalArgumentException("blank agent instructions");
            fields.put("instructions", input.instructions);
        }
        if (input.clearTone) fields.putNull("tone");
        else if (input.tone != null) {
            if (!java.util.Arrays.asList(
                            "concise_professional",
                            "concise_casual",
                            "expanded_professional",
                            "expanded_casual")
                    .contains(input.tone)) throw new IllegalArgumentException("invalid agent tone");
            fields.put("tone", input.tone);
        }
        if (input.actions != null) {
            com.fasterxml.jackson.databind.node.ArrayNode enabled = fields.putArray("actions");
            for (String action : input.actions) {
                if (!java.util.Arrays.asList(
                                "draft_reply",
                                "forward_thread",
                                "add_labels",
                                "assign_thread",
                                "mark_as_spam",
                                "archive",
                                "move_to_trash")
                        .contains(action))
                    throw new IllegalArgumentException("invalid agent action");
                enabled.add(action);
            }
        }
        return selected(fields);
    }

    static ObjectNode broadcast(UpdateBroadcastInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.name != null) {
            if (isBlank(input.name)) throw new IllegalArgumentException("invalid name setting");
            fields.put("name", input.name);
        }
        if (input.segmentId != null) {
            if (isBlank(input.segmentId))
                throw new IllegalArgumentException("invalid segment_id setting");
            fields.put("segment_id", input.segmentId);
        }
        if (input.from != null) {
            if (isBlank(input.from)) throw new IllegalArgumentException("invalid from setting");
            fields.put("from", input.from);
        }
        if (input.subject != null) {
            if (isBlank(input.subject))
                throw new IllegalArgumentException("invalid subject setting");
            fields.put("subject", input.subject);
        }
        if (input.replyTo != null) {
            input.replyTo.forEach(fields.putArray("reply_to")::add);
        }
        if (input.previewText != null) {
            fields.put("preview_text", input.previewText);
        }
        if (input.html != null) {
            fields.put("html", input.html);
        }
        if (input.text != null) {
            fields.put("text", input.text);
        }
        if (input.topicId != null) {
            fields.put("topic_id", input.topicId);
        }
        return selected(fields);
    }

    static ObjectNode webhook(UpdateWebhookInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.endpoint != null) {
            if (!input.endpoint.startsWith("https://"))
                throw new IllegalArgumentException("invalid endpoint setting");
            fields.put("endpoint", input.endpoint);
        }
        if (input.events != null) {
            if (input.events.isEmpty())
                throw new IllegalArgumentException("invalid events setting");
            input.events.forEach(fields.putArray("events")::add);
        }
        if (input.status != null) {
            if (!("enabled".equals(input.status) || "disabled".equals(input.status)))
                throw new IllegalArgumentException("invalid status setting");
            fields.put("status", input.status);
        }
        return selected(fields);
    }

    static ObjectNode inboxDraft(UpdateInboxDraftInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.to != null) {
            if (input.to.stream().anyMatch(ResendClient::isBlank))
                throw new IllegalArgumentException("invalid to setting");
            input.to.forEach(fields.putArray("to")::add);
        }
        if (input.cc != null) {
            if (input.cc.stream().anyMatch(ResendClient::isBlank))
                throw new IllegalArgumentException("invalid cc setting");
            input.cc.forEach(fields.putArray("cc")::add);
        }
        if (input.bcc != null) {
            if (input.bcc.stream().anyMatch(ResendClient::isBlank))
                throw new IllegalArgumentException("invalid bcc setting");
            input.bcc.forEach(fields.putArray("bcc")::add);
        }
        if (input.subject != null) {
            fields.put("subject", input.subject);
        }
        if (input.text != null) {
            fields.put("text", input.text);
        }
        if (input.html != null) {
            fields.put("html", input.html);
        }
        return selected(fields);
    }

    static ObjectNode event(UpdateEventInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.schema == null) {
            if (!input.clearSchema)
                throw new IllegalArgumentException("select a schema to replace or clear");
            return fields.putNull("schema");
        }
        if (input.clearSchema)
            throw new IllegalArgumentException("cannot replace and clear the schema together");
        ObjectNode schema = fields.putObject("schema");
        input.schema.forEach((key, kind) -> {
            if (isBlank(key)
                    || !java.util.Arrays.asList("string", "number", "boolean", "date")
                            .contains(kind))
                throw new IllegalArgumentException("invalid event schema field");
            schema.put(key, kind);
        });
        return fields;
    }

    static ObjectNode scheduledEmail(UpdateScheduledEmailInput input) {
        return scheduleFields(input.scheduledAt);
    }

    static ObjectNode scheduleFields(String scheduledAt) {
        java.util.regex.Matcher timestamp = SCHEDULE_TIMESTAMP.matcher(scheduledAt);
        if (!timestamp.matches())
            throw new IllegalArgumentException("invalid scheduled email timestamp");
        try {
            java.time.LocalDate.of(
                    Integer.parseInt(timestamp.group(1)),
                    Integer.parseInt(timestamp.group(2)),
                    Integer.parseInt(timestamp.group(3)));
        } catch (java.time.DateTimeException invalid) {
            throw new IllegalArgumentException("invalid scheduled email date", invalid);
        }
        if (Integer.parseInt(timestamp.group(4)) >= 24
                || Integer.parseInt(timestamp.group(5)) >= 60
                || Integer.parseInt(timestamp.group(6)) >= 60
                || (timestamp.group(7) != null
                        && (Integer.parseInt(timestamp.group(7)) > 24
                                || Integer.parseInt(timestamp.group(8)) > 60)))
            throw new IllegalArgumentException("invalid scheduled email time or offset");
        return JsonNodeFactory.instance.objectNode().put("scheduled_at", scheduledAt);
    }

    static ObjectNode contactProperty(UpdateContactPropertyInput input) {
        if (input.fallbackValue == null
                || !(input.fallbackValue.isTextual() || input.fallbackValue.isNumber()))
            throw new IllegalArgumentException("a string or number fallback is required");
        return JsonNodeFactory.instance
                .objectNode()
                .set("fallback_value", ResendClient.untypedJSON(input.fallbackValue));
    }

    static ObjectNode contactTopics(UpdateContactTopicsInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        ArrayNode topics = fields.putArray("topics");
        for (ContactTopicSubscription topic : input.topics) {
            if (topic == null
                    || isBlank(topic.id)
                    || !("opt_in".equals(topic.subscription)
                            || "opt_out".equals(topic.subscription)))
                throw new IllegalArgumentException("invalid contact topic subscription");
            topics.addObject().put("id", topic.id).put("subscription", topic.subscription);
        }
        return fields;
    }

    static ObjectNode updateTemplate(UpdateTemplateInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.name != null) fields.put("name", input.name);
        if (input.alias != null) fields.put("alias", input.alias);
        if (input.from != null) fields.put("from", input.from);
        if (input.subject != null) fields.put("subject", input.subject);
        if (input.html != null) fields.put("html", input.html);
        if (input.text != null) fields.put("text", input.text);

        if (input.replyTo != null) fields.set("reply_to", ResendClient.encodeFields(input.replyTo));
        if (input.variables != null)
            fields.set("variables", ResendClient.encodeFields(input.variables));
        return selected(fields);
    }

    private static final java.util.Set<String> NODE_TYPES =
            new java.util.HashSet<>(
                    java.util.Arrays.asList(
                            "trigger",
                            "send_email",
                            "delay",
                            "wait_for_event",
                            "condition",
                            "contact_update",
                            "contact_delete",
                            "add_to_segment"));
    private static final java.util.Set<String> EDGE_TYPES =
            new java.util.HashSet<>(
                    java.util.Arrays.asList(
                            "",
                            "default",
                            "condition_met",
                            "condition_not_met",
                            "timeout",
                            "event_received"));

    static ObjectNode updateAutomation(UpdateAutomationInput input) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        if (input.name != null) {
            if (isBlank(input.name)) throw new IllegalArgumentException("blank automation name");
            fields.put("name", input.name);
        }
        if (input.status != null) {
            if (!("enabled".equals(input.status) || "disabled".equals(input.status)))
                throw new IllegalArgumentException("invalid status");
            fields.put("status", input.status);
        }
        if ((input.steps == null) != (input.connections == null))
            throw new IllegalArgumentException("replace both graph lists");
        if (input.steps != null) {
            if (input.steps.isEmpty() || input.steps.size() > 150)
                throw new IllegalArgumentException("invalid step count");
            java.util.Set<String> keys = new java.util.HashSet<>();
            boolean hasTrigger = false;
            for (AutomationStep node : input.steps) {
                if (node == null
                        || isBlank(node.key)
                        || !keys.add(node.key)
                        || !NODE_TYPES.contains(node.type)
                        || node.config == null
                        || node.config.isMissingNode())
                    throw new IllegalArgumentException("invalid automation step");
                hasTrigger |= "trigger".equals(node.type);
            }
            if (!hasTrigger) throw new IllegalArgumentException("automation requires a trigger");
            for (AutomationConnection edge : input.connections) {
                if (edge == null
                        || !keys.contains(edge.from)
                        || !keys.contains(edge.to)
                        || !EDGE_TYPES.contains(edge.type == null ? "" : edge.type))
                    throw new IllegalArgumentException("invalid graph connection");
            }
            fields.set("steps", ResendClient.encodeFields(input.steps));
            fields.set("connections", ResendClient.encodeFields(input.connections));
        }
        return selected(fields);
    }

    static ObjectNode batchRemoveSuppressions(BatchRemoveSuppressionsInput input) {
        boolean hasEmails = input.emails != null && !input.emails.isEmpty();
        boolean hasIds = input.ids != null && !input.ids.isEmpty();
        if (hasEmails == hasIds)
            throw new IllegalArgumentException("select exactly one of emails and ids");
        java.util.List<String> values = hasEmails ? input.emails : input.ids;
        if (values.size() > 100 || values.stream().anyMatch(ResendClient::isBlank))
            throw new IllegalArgumentException("invalid suppression selection");
        ObjectNode fields = JsonNodeFactory.instance.objectNode();
        fields.set(hasEmails ? "emails" : "ids", ResendClient.encodeFields(values));
        return fields;
    }
}
