// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed inputs and projected results for Resend Contacts queries. */
public final class ContactsModels {
    private ContactsModels() {}

    /** Resend fields for GetContactImportInput. */
    public static final class GetContactImportInput {
        /** ID is the import ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetContactImportInput from its wire fields. */
        @JsonCreator
        public GetContactImportInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Resend fields for ContactImportCounts. */
    public static final class ContactImportCounts {
        /** Total is the number of rows. */
        @JsonProperty("total")
        public final long total;

        /** Created is the number of new contacts. */
        @JsonProperty("created")
        public final long created;

        /** Updated is the number of changed contacts. */
        @JsonProperty("updated")
        public final long updated;

        /** Skipped is the number of ignored rows. */
        @JsonProperty("skipped")
        public final long skipped;

        /** Failed is the number of failed rows. */
        @JsonProperty("failed")
        public final long failed;

        /** Construct ContactImportCounts from its wire fields. */
        @JsonCreator
        public ContactImportCounts(
                @JsonProperty("total") long total,
                @JsonProperty("created") long created,
                @JsonProperty("updated") long updated,
                @JsonProperty("skipped") long skipped,
                @JsonProperty("failed") long failed) {
            this.total = total;
            this.created = created;
            this.updated = updated;
            this.skipped = skipped;
            this.failed = failed;
        }
    }

    /** Resend fields for ContactImport. */
    public static final class ContactImport {
        /** ID is the import ID. */
        @JsonProperty("id")
        public final String id;

        /** Status is queued, in_progress, completed, or failed. */
        @JsonProperty("status")
        public final String status;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** CompletedAt is the optional completion timestamp. */
        @JsonProperty("completed_at")
        public final String completedAt;

        /** Counts reports imported row outcomes. */
        @JsonProperty("counts")
        public final ContactImportCounts counts;

        /** Construct ContactImport from its wire fields. */
        @JsonCreator
        public ContactImport(
                @JsonProperty("id") String id,
                @JsonProperty("status") String status,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("completed_at") String completedAt,
                @JsonProperty("counts") ContactImportCounts counts) {
            this.id = id == null ? "" : id;
            this.status = status == null ? "" : status;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.completedAt = completedAt == null ? "" : completedAt;
            this.counts = counts == null ? new ContactImportCounts(0, 0, 0, 0, 0) : counts;
        }
    }

    /** Resend fields for ListContactImportsInput. */
    public static final class ListContactImportsInput {
        /** Status is queued, in_progress, completed, or failed; blank includes all. */
        @JsonProperty("status")
        public final String status;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive import ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListContactImportsInput from its wire fields. */
        @JsonCreator
        public ListContactImportsInput(
                @JsonProperty("status") String status,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.status = status == null ? "" : status;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for ContactImportPage. */
    public static final class ContactImportPage {
        /** Data contains contact import summaries. */
        @JsonProperty("data")
        public final List<ContactImport> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct ContactImportPage from its wire fields. */
        @JsonCreator
        public ContactImportPage(
                @JsonProperty("data") List<ContactImport> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for ListContactSegmentsInput. */
    public static final class ListContactSegmentsInput {
        /** ContactID is the contact ID or email address. */
        @JsonProperty("contactId")
        public final String contactId;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive segment ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListContactSegmentsInput from its wire fields. */
        @JsonCreator
        public ListContactSegmentsInput(
                @JsonProperty("contactId") String contactId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.contactId = contactId == null ? "" : contactId;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for ListSegmentContactsInput. */
    public static final class ListSegmentContactsInput {
        /** SegmentID is the segment ID. */
        @JsonProperty("segmentId")
        public final String segmentId;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive contact ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListSegmentContactsInput from its wire fields. */
        @JsonCreator
        public ListSegmentContactsInput(
                @JsonProperty("segmentId") String segmentId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.segmentId = segmentId == null ? "" : segmentId;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for GetContactTopicsInput. */
    public static final class GetContactTopicsInput {
        /** ContactID is the contact ID or email address. */
        @JsonProperty("contactId")
        public final String contactId;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive topic ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct GetContactTopicsInput from its wire fields. */
        @JsonCreator
        public GetContactTopicsInput(
                @JsonProperty("contactId") String contactId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.contactId = contactId == null ? "" : contactId;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for ContactTopic. */
    public static final class ContactTopic {
        /** ID is the topic ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the topic name. */
        @JsonProperty("name")
        public final String name;

        /** Description is optional topic text. */
        @JsonProperty("description")
        public final String description;

        /** Subscription is opt_in or opt_out. */
        @JsonProperty("subscription")
        public final String subscription;

        /** Construct ContactTopic from its wire fields. */
        @JsonCreator
        public ContactTopic(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description,
                @JsonProperty("subscription") String subscription) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.description = description == null ? "" : description;
            this.subscription = subscription == null ? "" : subscription;
        }
    }

    /** Resend fields for ContactTopicPage. */
    public static final class ContactTopicPage {
        /** Data contains topic subscription entries. */
        @JsonProperty("data")
        public final List<ContactTopic> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct ContactTopicPage from its wire fields. */
        @JsonCreator
        public ContactTopicPage(
                @JsonProperty("data") List<ContactTopic> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for GetSuppressionInput. */
    public static final class GetSuppressionInput {
        /** Suppression is the ID or email address. */
        @JsonProperty("suppression")
        public final String suppression;

        /** Construct GetSuppressionInput from its wire fields. */
        @JsonCreator
        public GetSuppressionInput(@JsonProperty("suppression") String suppression) {
            this.suppression = suppression == null ? "" : suppression;
        }
    }

    /** Resend fields for Suppression. */
    public static final class Suppression {
        /** ID is the provider suppression ID. */
        @JsonProperty("id")
        public final String id;

        /** Email is the suppressed address. */
        @JsonProperty("email")
        public final String email;

        /** Origin is bounce, complaint, or manual. */
        @JsonProperty("origin")
        public final String origin;

        /** SourceID is the event or email that caused suppression, when present. */
        @JsonProperty("source_id")
        public final String sourceId;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Construct Suppression from its wire fields. */
        @JsonCreator
        public Suppression(
                @JsonProperty("id") String id,
                @JsonProperty("email") String email,
                @JsonProperty("origin") String origin,
                @JsonProperty("source_id") String sourceId,
                @JsonProperty("created_at") String createdAt) {
            this.id = id == null ? "" : id;
            this.email = email == null ? "" : email;
            this.origin = origin == null ? "" : origin;
            this.sourceId = sourceId == null ? "" : sourceId;
            this.createdAt = createdAt == null ? "" : createdAt;
        }
    }

    /** Resend fields for ListSuppressionsInput. */
    public static final class ListSuppressionsInput {
        /** Origin is bounce, complaint, or manual; blank includes all. */
        @JsonProperty("origin")
        public final String origin;

        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive suppression cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListSuppressionsInput from its wire fields. */
        @JsonCreator
        public ListSuppressionsInput(
                @JsonProperty("origin") String origin,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.origin = origin == null ? "" : origin;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for SuppressionPage. */
    public static final class SuppressionPage {
        /** Data contains suppression metadata. */
        @JsonProperty("data")
        public final List<Suppression> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct SuppressionPage from its wire fields. */
        @JsonCreator
        public SuppressionPage(
                @JsonProperty("data") List<Suppression> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
