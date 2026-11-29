// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.isBlank;

import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;

import java.nio.charset.StandardCharsets;

final class ResourceUpdateFields {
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
}
