// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Inputs and results for Resend BroadcastRecipient queries. */
public final class BroadcastRecipientModels {
    private BroadcastRecipientModels() {}

    /** Filters recipients by event. */
    public static final class ListBroadcastRecipientsInput {
        /** ID is the broadcast ID. */
        @JsonProperty("id")
        public final String id;

        /**
         * Type is sent, delivered, opened, clicked, bounced, complained, unsubscribed, or
         * suppressed.
         */
        @JsonProperty("type")
        public final String type;

        /** Email optionally filters by an address substring. */
        @JsonProperty("email")
        public final String email;

        /**
         * BounceType optionally filters bounced events by permanent, transient, or undetermined.
         */
        @JsonProperty("bounceType")
        public final String bounceType;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive opaque recipient cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListBroadcastRecipientsInput from its wire fields. */
        @JsonCreator
        public ListBroadcastRecipientsInput(
                @JsonProperty("id") String id,
                @JsonProperty("type") String type,
                @JsonProperty("email") String email,
                @JsonProperty("bounceType") String bounceType,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.id = id == null ? "" : id;
            this.type = type == null ? "" : type;
            this.email = email == null ? "" : email;
            this.bounceType = bounceType == null ? "" : bounceType;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Contains a recipient event summary. */
    public static final class BroadcastRecipient {
        /** ID is an opaque pagination cursor. */
        @JsonProperty("id")
        public final String id;

        /** ContactID is the associated contact ID when available. */
        @JsonProperty("contact_id")
        public final String contactId;

        /** Email is the recipient address. */
        @JsonProperty("email")
        public final String email;

        /** Count is the number of matching events. */
        @JsonProperty("count")
        public final long count;

        /** BounceType classifies a bounced recipient. */
        @JsonProperty("bounce_type")
        public final String bounceType;

        /** Construct BroadcastRecipient from its wire fields. */
        @JsonCreator
        public BroadcastRecipient(
                @JsonProperty("id") String id,
                @JsonProperty("contact_id") String contactId,
                @JsonProperty("email") String email,
                @JsonProperty("count") long count,
                @JsonProperty("bounce_type") String bounceType) {
            this.id = id == null ? "" : id;
            this.contactId = contactId == null ? "" : contactId;
            this.email = email == null ? "" : email;
            this.count = count;
            this.bounceType = bounceType == null ? "" : bounceType;
        }
    }

    /** Contains one recipient page. */
    public static final class BroadcastRecipientPage {
        /** Data contains recipient event summaries. */
        @JsonProperty("data")
        public final List<BroadcastRecipient> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct BroadcastRecipientPage from its wire fields. */
        @JsonCreator
        public BroadcastRecipientPage(
                @JsonProperty("data") List<BroadcastRecipient> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
