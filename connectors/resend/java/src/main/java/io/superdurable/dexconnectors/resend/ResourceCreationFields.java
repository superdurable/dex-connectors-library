// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.resend.ResourceCreationModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;

import java.util.Arrays;

final class ResourceCreationFields {
    private ResourceCreationFields() {}

    static ObjectNode domainName(String name) {
        if (ResendClient.isBlank(name)
                || name.indexOf('/') >= 0
                || name.indexOf(' ') >= 0
                || name.indexOf('\t') >= 0
                || name.indexOf('\n') >= 0)
            throw new IllegalArgumentException("invalid domain name");
        return ResendClient.JSON.createObjectNode().put("name", name);
    }

    static ObjectNode claim(CreateDomainClaimInput input) {
        ObjectNode fields = domainName(input.name);
        if (!input.region.isEmpty()) {
            if (!Arrays.asList("us-east-1", "eu-west-1", "sa-east-1", "ap-northeast-1")
                    .contains(input.region))
                throw new IllegalArgumentException("invalid sending region");
            fields.put("region", input.region);
        }
        if (!input.customReturnPath.isEmpty())
            fields.put("custom_return_path", input.customReturnPath);
        if (!input.trackingSubdomain.isEmpty())
            fields.put("tracking_subdomain", input.trackingSubdomain);
        if (input.openTracking != null) fields.put("open_tracking", input.openTracking);
        if (input.clickTracking != null) fields.put("click_tracking", input.clickTracking);
        return fields;
    }

    static ObjectNode topic(CreateTopicInput input) {
        if (!("opt_in".equals(input.defaultSubscription)
                || "opt_out".equals(input.defaultSubscription)))
            throw new IllegalArgumentException("invalid topic subscription");
        ObjectNode fields =
                ResourceUpdateFields.topic(
                        new UpdateTopicInput(
                                "",
                                input.name,
                                input.description.isEmpty() ? null : input.description,
                                input.visibility.isEmpty() ? null : input.visibility));
        return fields.put("default_subscription", input.defaultSubscription);
    }

    static ObjectNode label(CreateInboxLabelInput input) {
        return ResourceUpdateFields.inboxLabel(
                new UpdateInboxLabelInput(
                        input.inboxId, "", input.name, input.color.isEmpty() ? null : input.color));
    }

    static ObjectNode property(CreateContactPropertyInput input) {
        if (!input.key.matches("[a-zA-Z0-9_]{1,50}")
                || !("string".equals(input.type) || "number".equals(input.type)))
            throw new IllegalArgumentException("invalid property key or type");
        ObjectNode fields =
                ResendClient.JSON.createObjectNode().put("key", input.key).put("type", input.type);
        if (input.fallbackValue != null && !input.fallbackValue.isNull()) {
            if ("string".equals(input.type) != input.fallbackValue.isTextual())
                throw new IllegalArgumentException("fallback must match the property type");
            fields.setAll(
                    ResourceUpdateFields.contactProperty(
                            new UpdateContactPropertyInput("", input.fallbackValue)));
        }
        return fields;
    }

    static ObjectNode event(CreateEventInput input) {
        if (ResendClient.isBlank(input.name) || input.name.startsWith("resend:"))
            throw new IllegalArgumentException("invalid event name");
        ObjectNode fields = ResendClient.JSON.createObjectNode().put("name", input.name);
        if (input.schema != null)
            fields.setAll(
                    ResourceUpdateFields.event(new UpdateEventInput("", input.schema, false)));
        return fields;
    }

    static ObjectNode webhook(CreateWebhookInput input) {
        if (!input.endpoint.startsWith("https://")
                || input.events.isEmpty()
                || input.events.stream().anyMatch(ResendClient::isBlank))
            throw new IllegalArgumentException(
                    "an HTTPS endpoint and nonblank event types are required");
        ObjectNode fields = ResendClient.JSON.createObjectNode().put("endpoint", input.endpoint);
        fields.set("events", ResendClient.JSON.valueToTree(input.events));
        return fields;
    }
}
