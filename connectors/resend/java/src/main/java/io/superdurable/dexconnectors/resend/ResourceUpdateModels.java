// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

/** Typed update requests and resource identifiers returned by Resend. */
public final class ResourceUpdateModels {
    private ResourceUpdateModels() {}

    /** Wire fields for UpdateContactInput. */
    public static final class UpdateContactInput {
        /** IDOrEmail is the contact ID or email address. */
        @JsonProperty("idOrEmail")
        public final String idOrEmail;

        /** FirstName is the contact's given name; blank clears it. */
        @JsonProperty("firstName")
        public final String firstName;

        /** LastName is the contact's family name; blank clears it. */
        @JsonProperty("lastName")
        public final String lastName;

        /** Unsubscribed is the desired global subscription state. */
        @JsonProperty("unsubscribed")
        public final boolean unsubscribed;

        /** Restore UpdateContactInput from wire fields. */
        @JsonCreator
        public UpdateContactInput(
                @JsonProperty("idOrEmail") String idOrEmail,
                @JsonProperty("firstName") String firstName,
                @JsonProperty("lastName") String lastName,
                @JsonProperty("unsubscribed") boolean unsubscribed) {
            this.idOrEmail = idOrEmail == null ? "" : idOrEmail;
            this.firstName = firstName == null ? "" : firstName;
            this.lastName = lastName == null ? "" : lastName;
            this.unsubscribed = unsubscribed;
        }
    }

    /** Wire fields for ContactReference. */
    public static final class ContactReference {
        /** ID is the changed contact's stable identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore ContactReference from wire fields. */
        @JsonCreator
        public ContactReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateDomainInput. */
    public static final class UpdateDomainInput {
        /** ID is the domain ID from Resend's Domains page. */
        @JsonProperty("id")
        public final String id;

        /** OpenTracking sets whether email opens are tracked. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("openTracking")
        public final Boolean openTracking;

        /** ClickTracking sets whether link clicks are tracked. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("clickTracking")
        public final Boolean clickTracking;

        /** TrackingSubdomain is the desired DNS label for tracking links. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("trackingSubdomain")
        public final String trackingSubdomain;

        /** TLS is opportunistic or enforced. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("tls")
        public final String tls;

        /** Sending is enabled or disabled; nil preserves the current capability. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("sending")
        public final String sending;

        /** Receiving is enabled or disabled; nil preserves the current capability. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("receiving")
        public final String receiving;

        /** Restore UpdateDomainInput from wire fields. */
        @JsonCreator
        public UpdateDomainInput(
                @JsonProperty("id") String id,
                @JsonProperty("openTracking") Boolean openTracking,
                @JsonProperty("clickTracking") Boolean clickTracking,
                @JsonProperty("trackingSubdomain") String trackingSubdomain,
                @JsonProperty("tls") String tls,
                @JsonProperty("sending") String sending,
                @JsonProperty("receiving") String receiving) {
            this.id = id == null ? "" : id;
            this.openTracking = openTracking;
            this.clickTracking = clickTracking;
            this.trackingSubdomain = trackingSubdomain;
            this.tls = tls;
            this.sending = sending;
            this.receiving = receiving;
        }
    }

    /** Wire fields for UpdateSegmentInput. */
    public static final class UpdateSegmentInput {
        /** ID is the segment ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the replacement segment name. */
        @JsonProperty("name")
        public final String name;

        /** Restore UpdateSegmentInput from wire fields. */
        @JsonCreator
        public UpdateSegmentInput(
                @JsonProperty("id") String id, @JsonProperty("name") String name) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
        }
    }

    /** Wire fields for SegmentReference. */
    public static final class SegmentReference {
        /** ID is the stable provider segment ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore SegmentReference from wire fields. */
        @JsonCreator
        public SegmentReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateTopicInput. */
    public static final class UpdateTopicInput {
        /** ID is the topic ID. */
        @JsonProperty("id")
        public final String id;

        /** Name changes the topic name when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** Description changes the description when non-nil; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("description")
        public final String description;

        /** Visibility changes public or private visibility when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("visibility")
        public final String visibility;

        /** Restore UpdateTopicInput from wire fields. */
        @JsonCreator
        public UpdateTopicInput(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description,
                @JsonProperty("visibility") String visibility) {
            this.id = id == null ? "" : id;
            this.name = name;
            this.description = description;
            this.visibility = visibility;
        }
    }

    /** Wire fields for TopicReference. */
    public static final class TopicReference {
        /** ID is the stable provider topic ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore TopicReference from wire fields. */
        @JsonCreator
        public TopicReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateInboxLabelInput. */
    public static final class UpdateInboxLabelInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** LabelID is the label ID. */
        @JsonProperty("labelId")
        public final String labelId;

        /** Name replaces the label name when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** Color replaces the #RRGGBB color when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("color")
        public final String color;

        /** Restore UpdateInboxLabelInput from wire fields. */
        @JsonCreator
        public UpdateInboxLabelInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("labelId") String labelId,
                @JsonProperty("name") String name,
                @JsonProperty("color") String color) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.labelId = labelId == null ? "" : labelId;
            this.name = name;
            this.color = color;
        }
    }

    /** Wire fields for InboxLabelReference. */
    public static final class InboxLabelReference {
        /** ID is the provider label ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore InboxLabelReference from wire fields. */
        @JsonCreator
        public InboxLabelReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateInboxInput. */
    public static final class UpdateInboxInput {
        /** ID is the inbox ID or email address. */
        @JsonProperty("id")
        public final String id;

        /** Name replaces the internal name when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** FromName replaces the recipient-visible name; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("fromName")
        public final String fromName;

        /** Restore UpdateInboxInput from wire fields. */
        @JsonCreator
        public UpdateInboxInput(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("fromName") String fromName) {
            this.id = id == null ? "" : id;
            this.name = name;
            this.fromName = fromName;
        }
    }

    /** Wire fields for InboxReference. */
    public static final class InboxReference {
        /** ID is the provider inbox ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore InboxReference from wire fields. */
        @JsonCreator
        public InboxReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateInboxAgentInput. */
    public static final class UpdateInboxAgentInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Instructions replaces the agent instructions when non-nil; do not include secrets. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("instructions")
        public final String instructions;

        /** ClearInstructions removes existing instructions. */
        @JsonProperty("clearInstructions")
        public final boolean clearInstructions;

        /** Tone replaces the agent's writing tone when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("tone")
        public final String tone;

        /** ClearTone removes an existing tone. */
        @JsonProperty("clearTone")
        public final boolean clearTone;

        /** Actions replaces the enabled action set when non-nil; empty disables all. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("actions")
        public final java.util.List<String> actions;

        /** Restore UpdateInboxAgentInput from wire fields. */
        @JsonCreator
        public UpdateInboxAgentInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("instructions") String instructions,
                @JsonProperty("clearInstructions") boolean clearInstructions,
                @JsonProperty("tone") String tone,
                @JsonProperty("clearTone") boolean clearTone,
                @JsonProperty("actions") java.util.List<String> actions) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.instructions = instructions;
            this.clearInstructions = clearInstructions;
            this.tone = tone;
            this.clearTone = clearTone;
            this.actions = actions;
        }
    }

    /** Wire fields for InboxAgentReference. */
    public static final class InboxAgentReference {
        /** ID is the provider agent ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore InboxAgentReference from wire fields. */
        @JsonCreator
        public InboxAgentReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }
}
