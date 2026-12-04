// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed inputs and projected results for Resend Webhooks queries. */
public final class WebhooksModels {
    private WebhooksModels() {}

    /** Resend fields for GetWebhookInput. */
    public static final class GetWebhookInput {
        /** ID is the webhook ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetWebhookInput from its wire fields. */
        @JsonCreator
        public GetWebhookInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Resend fields for Webhook. */
    public static final class Webhook {
        /** ID is the webhook ID. */
        @JsonProperty("id")
        public final String id;

        /** Endpoint is the HTTPS receiver URL. */
        @JsonProperty("endpoint")
        public final String endpoint;

        /** Events contains subscribed provider event types. */
        @JsonProperty("events")
        public final List<String> events;

        /** Status is enabled or disabled. */
        @JsonProperty("status")
        public final String status;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Construct Webhook from its wire fields. */
        @JsonCreator
        public Webhook(
                @JsonProperty("id") String id,
                @JsonProperty("endpoint") String endpoint,
                @JsonProperty("events") List<String> events,
                @JsonProperty("status") String status,
                @JsonProperty("created_at") String createdAt) {
            this.id = id == null ? "" : id;
            this.endpoint = endpoint == null ? "" : endpoint;
            this.events = events == null ? Collections.emptyList() : events;
            this.status = status == null ? "" : status;
            this.createdAt = createdAt == null ? "" : createdAt;
        }
    }

    /** Resend fields for ListWebhooksInput. */
    public static final class ListWebhooksInput {
        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive webhook cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListWebhooksInput from its wire fields. */
        @JsonCreator
        public ListWebhooksInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for WebhookPage. */
    public static final class WebhookPage {
        /** Data contains webhook metadata. */
        @JsonProperty("data")
        public final List<Webhook> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct WebhookPage from its wire fields. */
        @JsonCreator
        public WebhookPage(
                @JsonProperty("data") List<Webhook> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for GetWebhookEventInput. */
    public static final class GetWebhookEventInput {
        /** WebhookID is the subscription ID. */
        @JsonProperty("webhookId")
        public final String webhookId;

        /** EventID is the delivery event ID. */
        @JsonProperty("eventId")
        public final String eventId;

        /** Construct GetWebhookEventInput from its wire fields. */
        @JsonCreator
        public GetWebhookEventInput(
                @JsonProperty("webhookId") String webhookId,
                @JsonProperty("eventId") String eventId) {
            this.webhookId = webhookId == null ? "" : webhookId;
            this.eventId = eventId == null ? "" : eventId;
        }
    }

    /** Resend fields for WebhookEvent. */
    public static final class WebhookEvent {
        /** ID is the event ID. */
        @JsonProperty("id")
        public final String id;

        /** Type is the provider event type. */
        @JsonProperty("type")
        public final String type;

        /** CreatedAt is the event timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Status is pending, attempting, success, or failed. */
        @JsonProperty("status")
        public final String status;

        /** NextAttemptAt is the next scheduled attempt timestamp, when present. */
        @JsonProperty("next_attempt_at")
        public final String nextAttemptAt;

        /** Construct WebhookEvent from its wire fields. */
        @JsonCreator
        public WebhookEvent(
                @JsonProperty("id") String id,
                @JsonProperty("type") String type,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("status") String status,
                @JsonProperty("next_attempt_at") String nextAttemptAt) {
            this.id = id == null ? "" : id;
            this.type = type == null ? "" : type;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.status = status == null ? "" : status;
            this.nextAttemptAt = nextAttemptAt == null ? "" : nextAttemptAt;
        }
    }

    /** Resend fields for ListWebhookEventsInput. */
    public static final class ListWebhookEventsInput {
        /** WebhookID is the subscription ID. */
        @JsonProperty("webhookId")
        public final String webhookId;

        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive event cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListWebhookEventsInput from its wire fields. */
        @JsonCreator
        public ListWebhookEventsInput(
                @JsonProperty("webhookId") String webhookId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.webhookId = webhookId == null ? "" : webhookId;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for WebhookEventPage. */
    public static final class WebhookEventPage {
        /** Data contains delivery event metadata. */
        @JsonProperty("data")
        public final List<WebhookEvent> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct WebhookEventPage from its wire fields. */
        @JsonCreator
        public WebhookEventPage(
                @JsonProperty("data") List<WebhookEvent> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for ListWebhookEventAttemptsInput. */
    public static final class ListWebhookEventAttemptsInput {
        /** WebhookID is the subscription ID. */
        @JsonProperty("webhookId")
        public final String webhookId;

        /** EventID is the delivery event ID. */
        @JsonProperty("eventId")
        public final String eventId;

        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive attempt cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListWebhookEventAttemptsInput from its wire fields. */
        @JsonCreator
        public ListWebhookEventAttemptsInput(
                @JsonProperty("webhookId") String webhookId,
                @JsonProperty("eventId") String eventId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.webhookId = webhookId == null ? "" : webhookId;
            this.eventId = eventId == null ? "" : eventId;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for WebhookEventAttempt. */
    public static final class WebhookEventAttempt {
        /** ID is the attempt ID. */
        @JsonProperty("id")
        public final String id;

        /** HTTPStatusCode is the receiver response status. */
        @JsonProperty("http_status_code")
        public final long httpStatusCode;

        /** SentAt is the delivery timestamp. */
        @JsonProperty("sent_at")
        public final String sentAt;

        /** Construct WebhookEventAttempt from its wire fields. */
        @JsonCreator
        public WebhookEventAttempt(
                @JsonProperty("id") String id,
                @JsonProperty("http_status_code") long httpStatusCode,
                @JsonProperty("sent_at") String sentAt) {
            this.id = id == null ? "" : id;
            this.httpStatusCode = httpStatusCode;
            this.sentAt = sentAt == null ? "" : sentAt;
        }
    }

    /** Resend fields for WebhookEventAttemptPage. */
    public static final class WebhookEventAttemptPage {
        /** Data contains delivery status metadata. */
        @JsonProperty("data")
        public final List<WebhookEventAttempt> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct WebhookEventAttemptPage from its wire fields. */
        @JsonCreator
        public WebhookEventAttemptPage(
                @JsonProperty("data") List<WebhookEventAttempt> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
