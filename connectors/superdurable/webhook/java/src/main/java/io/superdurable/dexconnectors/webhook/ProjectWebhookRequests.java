// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;
import io.superdurable.dexconnectors.sdk.webhooktrigger.*;

import java.io.IOException;
import java.util.*;

/** Binds one webhook HTTP endpoint to a project's configured requestReceived routes. */
public final class ProjectWebhookRequests {
    private ProjectWebhookRequests() {}

    /** Resolve each binding and its durable inbox before serving verified requests. */
    public static WebhookEndpointRunner newProjectRequestReceivedEndpointRunner(
            LoadedProject project,
            String connectionName,
            Map<String, TriggerTarget<WebhookRequestEvent>> routes)
            throws IOException {
        WebhookEndpoint<SecretString, WebhookRequestEvent> endpoint =
                WebhookClient.fromProject(project, connectionName)
                        .requestReceivedEndpoint(connectionName);
        List<TriggerRunner> runners = new ArrayList<>();
        Set<String> names = new HashSet<>();
        TriggerDefinition definition = GeneratedTriggerBindings.requestReceivedTriggerDefinition();
        for (Map.Entry<String, TriggerTarget<WebhookRequestEvent>> route : routes.entrySet()) {
            String name = route.getKey().trim();
            if (name.isEmpty() || !names.add(name))
                throw new IllegalArgumentException("Missing or duplicate webhook binding");
            TriggerInboxKey key =
                    new TriggerInboxKey("webhook", connectionName, "requestReceived", name);
            JsonNode config =
                    TriggerEventCodec.decodeTriggerConfiguration(
                            project.getConfiguration(), key, JsonNode.class);
            if (!config.isObject())
                throw new IllegalArgumentException("Invalid webhook binding settings");
            List<String> values = new ArrayList<>();
            if (config.has("matchValues")) {
                if (!config.get("matchValues").isArray())
                    throw new IllegalArgumentException("Expected webhook match values");
                for (JsonNode value : config.get("matchValues")) {
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Expected webhook match value text");
                    values.add(value.textValue());
                }
            }
            if (config.has("matchPointer") && !config.get("matchPointer").isTextual())
                throw new IllegalArgumentException("Expected webhook match pointer text");
            TriggerFilter<WebhookRequestEvent> filter =
                    RequestEventDecoder.bindingFilter(
                            config.path("matchPointer").asText(""), values);
            DurableTriggerTarget<WebhookRequestEvent> target =
                    new DurableTriggerTarget<>(
                            project.triggerInbox(key),
                            Objects.requireNonNull(route.getValue()),
                            (text, bytes) ->
                                    WebhookClient.JSON.readValue(bytes, WebhookRequestEvent.class),
                            null,
                            null);
            runners.add(
                    Triggers.newTrigger(
                            new TriggerConfig<>(
                                    definition,
                                    new TriggerBindingRef(
                                            new ConnectionRef("webhook", connectionName),
                                            definition.getTrigger(),
                                            name),
                                    endpoint.newSource(filter),
                                    target,
                                    null)));
        }
        return new WebhookEndpointRunner(endpoint, runners);
    }
}
