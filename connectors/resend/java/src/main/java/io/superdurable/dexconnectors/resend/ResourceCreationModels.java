// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;

import java.util.Collections;
import java.util.List;

/** Inputs and acknowledgements for Resend writes with provider read-back. */
public final class ResourceCreationModels {
    private ResourceCreationModels() {}

    /** Input for createContact. */
    public static final class CreateContactInput {
        /** Contact email address. */
        public final String email;

        /** Given name. */
        public final String firstName;

        /** Family name. */
        public final String lastName;

        /** Global unsubscribe state. */
        public final boolean unsubscribed;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateContactInput(
                @JsonProperty("email") String email,
                @JsonProperty("firstName") String firstName,
                @JsonProperty("lastName") String lastName,
                @JsonProperty("unsubscribed") boolean unsubscribed) {
            this.email = email == null ? "" : email;
            this.firstName = firstName == null ? "" : firstName;
            this.lastName = lastName == null ? "" : lastName;
            this.unsubscribed = unsubscribed;
        }
    }

    /** Input for createInbox. */
    public static final class CreateInboxInput {
        /** Inbox email address. */
        public final String emailAddress;

        /** Optional inbox name. */
        public final String name;

        /** Optional sender name. */
        public final String fromName;

        /** Whether receiving address forwarding is enabled. */
        public final boolean forwarding;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateInboxInput(
                @JsonProperty("emailAddress") String emailAddress,
                @JsonProperty("name") String name,
                @JsonProperty("fromName") String fromName,
                @JsonProperty("forwarding") boolean forwarding) {
            this.emailAddress = emailAddress == null ? "" : emailAddress;
            this.name = name == null ? "" : name;
            this.fromName = fromName == null ? "" : fromName;
            this.forwarding = forwarding;
        }
    }

    /** Input for createSuppression. */
    public static final class CreateSuppressionInput {
        /** Address to suppress. */
        public final String email;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateSuppressionInput(@JsonProperty("email") String email) {
            this.email = email == null ? "" : email;
        }
    }

    /** Input for batchAddSuppressions. */
    public static final class BatchAddSuppressionsInput {
        /** One through 100 nonblank addresses to suppress. */
        public final List<String> emails;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public BatchAddSuppressionsInput(@JsonProperty("emails") List<String> emails) {
            this.emails = emails == null ? Collections.emptyList() : emails;
        }
    }

    /** Input for sendBroadcast. */
    public static final class SendBroadcastInput {
        /** Broadcast identifier. */
        public final String id;

        /** Optional RFC 3339 schedule. Empty selects immediate delivery. */
        public final String scheduledAt;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public SendBroadcastInput(
                @JsonProperty("id") String id, @JsonProperty("scheduledAt") String scheduledAt) {
            this.id = id == null ? "" : id;
            this.scheduledAt = scheduledAt == null ? "" : scheduledAt;
        }
    }

    /** Identifier of a newly added suppression. */
    public static final class SuppressionReference {
        /** Provider identifier of the suppression. */
        public final String id;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public SuppressionReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Suppressions acknowledged by one batch addition. */
    public static final class SuppressionBatch {
        /** Acknowledged suppressions in provider order. */
        public final List<SuppressionReference> data;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public SuppressionBatch(@JsonProperty("data") List<SuppressionReference> data) {
            this.data = data == null ? Collections.emptyList() : data;
        }
    }

    /** Input for createDomain. */
    public static final class CreateDomainInput {
        /** Name is the DNS domain name to register. */
        @JsonProperty("name")
        public final String name;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateDomainInput(@JsonProperty("name") String name) {
            this.name = name == null ? "" : name;
        }
    }

    /** Input for createDomainClaim. */
    public static final class CreateDomainClaimInput {
        /** Name is the DNS domain to claim. */
        @JsonProperty("name")
        public final String name;

        /** Region is a Resend sending region; blank uses the provider default. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("region")
        public final String region;

        /** CustomReturnPath is the optional Return-Path subdomain. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("customReturnPath")
        public final String customReturnPath;

        /** OpenTracking controls open tracking when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("openTracking")
        public final Boolean openTracking;

        /** ClickTracking controls click tracking when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("clickTracking")
        public final Boolean clickTracking;

        /** TrackingSubdomain is the optional tracking DNS label. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("trackingSubdomain")
        public final String trackingSubdomain;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateDomainClaimInput(
                @JsonProperty("name") String name,
                @JsonProperty("region") String region,
                @JsonProperty("customReturnPath") String customReturnPath,
                @JsonProperty("openTracking") Boolean openTracking,
                @JsonProperty("clickTracking") Boolean clickTracking,
                @JsonProperty("trackingSubdomain") String trackingSubdomain) {
            this.name = name == null ? "" : name;
            this.region = region == null ? "" : region;
            this.customReturnPath = customReturnPath == null ? "" : customReturnPath;
            this.openTracking = openTracking;
            this.clickTracking = clickTracking;
            this.trackingSubdomain = trackingSubdomain == null ? "" : trackingSubdomain;
        }
    }

    /** Input for createInboxLabel. */
    public static final class CreateInboxLabelInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Name is unique within the inbox, ignoring case. */
        @JsonProperty("name")
        public final String name;

        /** Color is optional #RRGGBB; blank uses Resend's palette. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("color")
        public final String color;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateInboxLabelInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("name") String name,
                @JsonProperty("color") String color) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.name = name == null ? "" : name;
            this.color = color == null ? "" : color;
        }
    }

    /** Input for createSegment. */
    public static final class CreateSegmentInput {
        /** Name is the segment name. */
        @JsonProperty("name")
        public final String name;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateSegmentInput(@JsonProperty("name") String name) {
            this.name = name == null ? "" : name;
        }
    }

    /** Input for createTopic. */
    public static final class CreateTopicInput {
        /** Name is the topic name, up to 50 characters. */
        @JsonProperty("name")
        public final String name;

        /** DefaultSubscription is opt_in or opt_out. */
        @JsonProperty("defaultSubscription")
        public final String defaultSubscription;

        /** Description is optional text, up to 200 characters. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("description")
        public final String description;

        /** Visibility is public or private; blank uses Resend's private default. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("visibility")
        public final String visibility;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateTopicInput(
                @JsonProperty("name") String name,
                @JsonProperty("defaultSubscription") String defaultSubscription,
                @JsonProperty("description") String description,
                @JsonProperty("visibility") String visibility) {
            this.name = name == null ? "" : name;
            this.defaultSubscription = defaultSubscription == null ? "" : defaultSubscription;
            this.description = description == null ? "" : description;
            this.visibility = visibility == null ? "" : visibility;
        }
    }

    /** Input for createContactProperty. */
    public static final class CreateContactPropertyInput {
        /** Key is an alphanumeric or underscore identifier, at most 50 characters. */
        @JsonProperty("key")
        public final String key;

        /** Type is string or number and is immutable after creation. */
        @JsonProperty("type")
        public final String type;

        /** FallbackValue is an optional string or number matching Type. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("fallbackValue")
        public final JsonNode fallbackValue;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateContactPropertyInput(
                @JsonProperty("key") String key,
                @JsonProperty("type") String type,
                @JsonProperty("fallbackValue") JsonNode fallbackValue) {
            this.key = key == null ? "" : key;
            this.type = type == null ? "" : type;
            this.fallbackValue =
                    fallbackValue == null || fallbackValue.isNull() ? null : fallbackValue;
        }
    }

    /** Input for createWebhook. */
    public static final class CreateWebhookInput {
        /** Endpoint is the publicly reachable HTTPS receiver URL. */
        @JsonProperty("endpoint")
        public final String endpoint;

        /** Events contains the event types to deliver. */
        @JsonProperty("events")
        public final List<String> events;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateWebhookInput(
                @JsonProperty("endpoint") String endpoint,
                @JsonProperty("events") List<String> events) {
            this.endpoint = endpoint == null ? "" : endpoint;
            this.events = events == null ? Collections.emptyList() : events;
        }
    }

    /** Input for createEvent. */
    public static final class CreateEventInput {
        /** Name is the event name and cannot use Resend's reserved prefix. */
        @JsonProperty("name")
        public final String name;

        /** Schema maps payload keys to string, number, boolean, or date. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("schema")
        public final java.util.Map<String, String> schema;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateEventInput(
                @JsonProperty("name") String name,
                @JsonProperty("schema") java.util.Map<String, String> schema) {
            this.name = name == null ? "" : name;
            this.schema = schema;
        }
    }
}
