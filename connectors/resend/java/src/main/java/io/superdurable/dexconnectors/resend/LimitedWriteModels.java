// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;

import java.util.Map;

/** Inputs and delivery acknowledgements for Resend writes with a bounded resend policy. */
public final class LimitedWriteModels {
    private LimitedWriteModels() {}

    /** Input for duplicateTemplate. */
    public static final class DuplicateTemplateInput {
        /** Resend resource identifier to duplicate. */
        public final String id;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public DuplicateTemplateInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for duplicateAutomation. */
    public static final class DuplicateAutomationInput {
        /** Resend resource identifier to duplicate. */
        public final String id;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public DuplicateAutomationInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for duplicateBroadcast. */
    public static final class DuplicateBroadcastInput {
        /** Resend resource identifier to duplicate. */
        public final String id;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public DuplicateBroadcastInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for replayWebhookEvent. */
    public static final class ReplayWebhookEventInput {
        /** Resend webhook subscription identifier. */
        public final String webhookId;

        /** Identifier of the delivery to replay. */
        public final String eventId;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public ReplayWebhookEventInput(
                @JsonProperty("webhookId") String webhookId,
                @JsonProperty("eventId") String eventId) {
            this.webhookId = webhookId == null ? "" : webhookId;
            this.eventId = eventId == null ? "" : eventId;
        }
    }

    /** Input for sendEvent. */
    public static final class SendEventInput {
        /** Registered Resend event name. */
        public final String event;

        /** Contact identifier, used when email is empty. */
        public final String contactId;

        /** Recipient email address, used when contactId is empty. */
        public final String email;

        /** Optional event fields. An empty map is sent as an empty object. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        public final Map<String, JsonNode> payload;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public SendEventInput(
                @JsonProperty("event") String event,
                @JsonProperty("contactId") String contactId,
                @JsonProperty("email") String email,
                @JsonProperty("payload") Map<String, JsonNode> payload) {
            this.event = event == null ? "" : event;
            this.contactId = contactId == null ? "" : contactId;
            this.email = email == null ? "" : email;
            this.payload = payload;
        }
    }

    /** Acknowledgement of an event submitted to Resend. */
    public static final class EventSendReference {
        /** Registered Resend event name. */
        public final String event;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public EventSendReference(@JsonProperty("event") String event) {
            this.event = event == null ? "" : event;
        }
    }
}
