// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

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
}
