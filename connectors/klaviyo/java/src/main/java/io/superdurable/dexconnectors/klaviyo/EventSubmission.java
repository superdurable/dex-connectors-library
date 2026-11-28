// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

final class EventSubmission implements Mutation<CreateEventInput, EventAcceptance> {
    private final KlaviyoClient client;
    private final MutationDefinition definition =
            KlaviyoClient.definition("createEvent", MutationDefinition.class);

    EventSubmission(KlaviyoClient client) {
        this.client = client;
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, CreateEventInput input) {
        return GoCompatibleJson.sha256Hex(id.value().getBytes(StandardCharsets.UTF_8));
    }

    public MutationAttempt<EventAcceptance> invoke(Call call, CreateEventInput input)
            throws InterruptedException {
        if (input == null
                || !ProfileQueries.validEmail(input.email)
                || ProfileQueries.blank(input.metricName)
                || call.getIdempotencyKey() == null
                || call.getIdempotencyKey().isEmpty())
            return failed(
                    "defect",
                    FailureKind.VALIDATION,
                    "Email, metric name and call identity are required");
        ObjectNode event = KlaviyoClient.JSON.createObjectNode();
        ObjectNode data = event.putObject("data");
        data.put("type", "event");
        ObjectNode attributes = data.putObject("attributes");
        attributes.set("properties", KlaviyoClient.JSON.valueToTree(input.properties));
        ObjectNode metric = attributes.putObject("metric").putObject("data");
        metric.put("type", "metric").putObject("attributes").put("name", input.metricName);
        ObjectNode profile = attributes.putObject("profile").putObject("data");
        profile.put("type", "profile").putObject("attributes").put("email", input.email);
        attributes.put("unique_id", call.getIdempotencyKey());
        byte[] payload =
                event.toString()
                        .replace("&", "\\u0026")
                        .replace("<", "\\u003c")
                        .replace(">", "\\u003e")
                        .replace("\u2028", "\\u2028")
                        .replace("\u2029", "\\u2029")
                        .getBytes(StandardCharsets.UTF_8);
        if (payload.length > 1 << 20)
            return failed("defect", FailureKind.VALIDATION, "Event payload too large");
        try (ProviderHttpResponse response = client.send(call, "POST", "/events", payload)) {
            int status = response.getStatusCode();
            if (KlaviyoClient.retries(status))
                return retry(FailureKind.AVAILABILITY, KlaviyoClient.retryDelay(response));
            switch (status) {
                case 202:
                    return MutationAttempt.branch(
                            "accepted", new EventAcceptance(true), Receipt.empty());
                case 400:
                case 401:
                case 403:
                case 404:
                case 411:
                case 413:
                case 414:
                case 415:
                case 422:
                    return failed(
                            "providerRejected",
                            KlaviyoClient.rejection(status),
                            "Klaviyo rejected the event");
                default:
                    return retry(FailureKind.AVAILABILITY, Duration.ZERO);
            }
        } catch (KlaviyoClient.CredentialFailure e) {
            return e.kind == FailureKind.AUTHENTICATION
                    ? failed("defect", e.kind, "Invalid credentials")
                    : retry(e.kind, Duration.ZERO);
        } catch (IOException e) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private static MutationAttempt<EventAcceptance> failed(
            String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(
                branch,
                new EventAcceptance(false),
                Receipt.empty(),
                new Failure(kind, "klaviyo", "createEvent", message));
    }

    private static MutationAttempt<EventAcceptance> retry(FailureKind kind, Duration delay) {
        return MutationAttempt.retry(
                new Failure(kind, "klaviyo", "createEvent", "Klaviyo event submission unavailable"),
                delay);
    }
}
