// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.WebhooksModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class WebhooksQueries {
    private WebhooksQueries() {}

    private static Webhook decodeWebhook(JsonNode fields) {
        return new Webhook(
                text(field(fields, "id")),
                text(field(fields, "endpoint")),
                records(field(fields, "events"), false, ResendClient::text),
                text(field(fields, "status")),
                text(field(fields, "created_at")));
    }

    private static WebhookPage decodeWebhookPage(JsonNode fields) {
        return new WebhookPage(
                records(field(fields, "data"), true, row -> decodeWebhook(object(row))),
                flag(fields, "has_more"));
    }

    private static WebhookEvent decodeWebhookEvent(JsonNode fields) {
        return new WebhookEvent(
                text(field(fields, "id")),
                text(field(fields, "type")),
                text(field(fields, "created_at")),
                text(field(fields, "status")),
                text(field(fields, "next_attempt_at")));
    }

    private static WebhookEventPage decodeWebhookEventPage(JsonNode fields) {
        return new WebhookEventPage(
                records(field(fields, "data"), true, row -> decodeWebhookEvent(object(row))),
                flag(fields, "has_more"));
    }

    private static WebhookEventAttempt decodeWebhookEventAttempt(JsonNode fields) {
        return new WebhookEventAttempt(
                text(field(fields, "id")),
                integer(field(fields, "http_status_code")),
                text(field(fields, "sent_at")));
    }

    private static WebhookEventAttemptPage decodeWebhookEventAttemptPage(JsonNode fields) {
        return new WebhookEventAttemptPage(
                records(field(fields, "data"), true, row -> decodeWebhookEventAttempt(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetWebhookInput, Webhook> getWebhook(ResendClient client) {
        return client.resourceQuery(
                "getWebhook",
                "found",
                new Webhook("", "", Collections.emptyList(), "", ""),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    return "/webhooks/" + encodedSegment(input.id);
                },
                fields -> {
                    Webhook value = decodeWebhook(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListWebhooksInput, WebhookPage> listWebhooks(ResendClient client) {
        return client.resourceQuery(
                "listWebhooks",
                "listed",
                new WebhookPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/webhooks" + query;
                },
                WebhooksQueries::decodeWebhookPage);
    }

    static Query<GetWebhookEventInput, WebhookEvent> getWebhookEvent(ResendClient client) {
        return client.resourceQuery(
                "getWebhookEvent",
                "found",
                new WebhookEvent("", "", "", "", ""),
                input -> {
                    if (input == null || isBlank(input.webhookId) || isBlank(input.eventId))
                        return null;
                    return "/webhooks/"
                            + encodedSegment(input.webhookId)
                            + "/events/"
                            + encodedSegment(input.eventId);
                },
                fields -> {
                    WebhookEvent value = decodeWebhookEvent(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListWebhookEventsInput, WebhookEventPage> listWebhookEvents(ResendClient client) {
        return client.resourceQuery(
                "listWebhookEvents",
                "listed",
                new WebhookEventPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.webhookId)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/webhooks/" + encodedSegment(input.webhookId) + "/events" + query;
                },
                WebhooksQueries::decodeWebhookEventPage);
    }

    static Query<ListWebhookEventAttemptsInput, WebhookEventAttemptPage> listWebhookEventAttempts(
            ResendClient client) {
        return client.resourceQuery(
                "listWebhookEventAttempts",
                "listed",
                new WebhookEventAttemptPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.webhookId) || isBlank(input.eventId))
                        return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/webhooks/"
                            + encodedSegment(input.webhookId)
                            + "/events/"
                            + encodedSegment(input.eventId)
                            + "/attempts"
                            + query;
                },
                WebhooksQueries::decodeWebhookEventAttemptPage);
    }
}
