// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.Collections;
import java.util.List;

/** Typed inputs and projected results for Resend resource queries. */
public final class ResendModels {
    private ResendModels() {}

    /** Input for the getEmail query. */
    public static final class GetEmailInput {
        /** Provider resource ID. */
        @JsonProperty("id")
        public final String id;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public GetEmailInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for the listEmails query. */
    public static final class ListEmailsInput {
        /** Page size from 1 to 100. Zero uses the provider default. */
        @JsonProperty("limit")
        public final long limit;

        /** Exclusive cursor, blank for the first page. */
        @JsonProperty("after")
        public final String after;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public ListEmailsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Input for the getContact query. */
    public static final class GetContactInput {
        /** Contact ID or email address. */
        @JsonProperty("idOrEmail")
        public final String idOrEmail;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public GetContactInput(@JsonProperty("idOrEmail") String idOrEmail) {
            this.idOrEmail = idOrEmail == null ? "" : idOrEmail;
        }
    }

    /** Input for the listContacts query. */
    public static final class ListContactsInput {
        /** Page size from 1 to 100. Zero uses the provider default. */
        @JsonProperty("limit")
        public final long limit;

        /** Exclusive cursor, blank for the first page. */
        @JsonProperty("after")
        public final String after;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public ListContactsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Input for the getDomain query. */
    public static final class GetDomainInput {
        /** Provider resource ID. */
        @JsonProperty("id")
        public final String id;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public GetDomainInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for the listDomains query. */
    public static final class ListDomainsInput {
        /** Page size from 1 to 100. Zero uses the provider default. */
        @JsonProperty("limit")
        public final long limit;

        /** Exclusive cursor, blank for the first page. */
        @JsonProperty("after")
        public final String after;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public ListDomainsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Input for the getSegment query. */
    public static final class GetSegmentInput {
        /** Provider resource ID. */
        @JsonProperty("id")
        public final String id;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public GetSegmentInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for the listSegments query. */
    public static final class ListSegmentsInput {
        /** Page size from 1 to 100. Zero uses the provider default. */
        @JsonProperty("limit")
        public final long limit;

        /** Exclusive cursor, blank for the first page. */
        @JsonProperty("after")
        public final String after;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public ListSegmentsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Input for the getTopic query. */
    public static final class GetTopicInput {
        /** Provider resource ID. */
        @JsonProperty("id")
        public final String id;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public GetTopicInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for the listTopics query. */
    public static final class ListTopicsInput {
        /** Page size from 1 to 100. Zero uses the provider default. */
        @JsonProperty("limit")
        public final long limit;

        /** Exclusive cursor, blank for the first page. */
        @JsonProperty("after")
        public final String after;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public ListTopicsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Input for the getBroadcast query. */
    public static final class GetBroadcastInput {
        /** Provider resource ID. */
        @JsonProperty("id")
        public final String id;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public GetBroadcastInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Input for the listBroadcasts query. */
    public static final class ListBroadcastsInput {
        /** Page size from 1 to 100. Zero uses the provider default. */
        @JsonProperty("limit")
        public final long limit;

        /** Exclusive cursor, blank for the first page. */
        @JsonProperty("after")
        public final String after;

        /** Bind the wire fields for this input. */
        @JsonCreator
        public ListBroadcastsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend Email result. */
    public static final class Email {
        /** Stable sent email ID. */
        @JsonProperty("id")
        public final String id;

        /** Sender address. */
        @JsonProperty("from")
        public final String from;

        /** Recipient addresses. */
        @JsonProperty("to")
        public final List<String> to;

        /** Email subject. */
        @JsonProperty("subject")
        public final String subject;

        /** Provider creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public Email(
                @JsonProperty("id") String id,
                @JsonProperty("from") String from,
                @JsonProperty("to") List<String> to,
                @JsonProperty("subject") String subject,
                @JsonProperty("created_at") String createdAt) {
            this.id = id == null ? "" : id;
            this.from = from == null ? "" : from;
            this.to = to == null ? Collections.emptyList() : to;
            this.subject = subject == null ? "" : subject;
            this.createdAt = createdAt == null ? "" : createdAt;
        }
    }

    /** Resend EmailPage result. */
    public static final class EmailPage {
        /** Records in provider order. */
        @JsonProperty("data")
        public final List<Email> data;

        /** Whether another page is available. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public EmailPage(
                @JsonProperty("data") List<Email> data, @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend Contact result. */
    public static final class Contact {
        /** Stable contact ID. */
        @JsonProperty("id")
        public final String id;

        /** Contact email address. */
        @JsonProperty("email")
        public final String email;

        /** Given name, empty when absent. */
        @JsonProperty("first_name")
        public final String firstName;

        /** Family name, empty when absent. */
        @JsonProperty("last_name")
        public final String lastName;

        /** Whether this contact has unsubscribed. */
        @JsonProperty("unsubscribed")
        public final boolean unsubscribed;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public Contact(
                @JsonProperty("id") String id,
                @JsonProperty("email") String email,
                @JsonProperty("first_name") String firstName,
                @JsonProperty("last_name") String lastName,
                @JsonProperty("unsubscribed") boolean unsubscribed) {
            this.id = id == null ? "" : id;
            this.email = email == null ? "" : email;
            this.firstName = firstName == null ? "" : firstName;
            this.lastName = lastName == null ? "" : lastName;
            this.unsubscribed = unsubscribed;
        }
    }

    /** Resend ContactPage result. */
    public static final class ContactPage {
        /** Records in provider order. */
        @JsonProperty("data")
        public final List<Contact> data;

        /** Whether another page is available. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public ContactPage(
                @JsonProperty("data") List<Contact> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend Domain result. */
    public static final class Domain {
        /** Stable sending domain ID. */
        @JsonProperty("id")
        public final String id;

        /** DNS domain name. */
        @JsonProperty("name")
        public final String name;

        /** Provider verification status. */
        @JsonProperty("status")
        public final String status;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public Domain(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("status") String status) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.status = status == null ? "" : status;
        }
    }

    /** Resend DomainPage result. */
    public static final class DomainPage {
        /** Records in provider order. */
        @JsonProperty("data")
        public final List<Domain> data;

        /** Whether another page is available. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public DomainPage(
                @JsonProperty("data") List<Domain> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend Segment result. */
    public static final class Segment {
        /** The stable provider segment ID. */
        @JsonProperty("id")
        public final String id;

        /** The segment name. */
        @JsonProperty("name")
        public final String name;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public Segment(@JsonProperty("id") String id, @JsonProperty("name") String name) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
        }
    }

    /** Resend SegmentPage result. */
    public static final class SegmentPage {
        /** Records in provider order. */
        @JsonProperty("data")
        public final List<Segment> data;

        /** Whether another page is available. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public SegmentPage(
                @JsonProperty("data") List<Segment> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend Topic result. */
    public static final class Topic {
        /** The stable provider topic ID. */
        @JsonProperty("id")
        public final String id;

        /** The topic name. */
        @JsonProperty("name")
        public final String name;

        /** Is optional text. */
        @JsonProperty("description")
        public final String description;

        /** Is opt_in or opt_out. */
        @JsonProperty("default_subscription")
        public final String defaultSubscription;

        /** Is public or private. */
        @JsonProperty("visibility")
        public final String visibility;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public Topic(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description,
                @JsonProperty("default_subscription") String defaultSubscription,
                @JsonProperty("visibility") String visibility) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.description = description == null ? "" : description;
            this.defaultSubscription = defaultSubscription == null ? "" : defaultSubscription;
            this.visibility = visibility == null ? "" : visibility;
        }
    }

    /** Resend TopicPage result. */
    public static final class TopicPage {
        /** Records in provider order. */
        @JsonProperty("data")
        public final List<Topic> data;

        /** Whether another page is available. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public TopicPage(
                @JsonProperty("data") List<Topic> data, @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend Broadcast result. */
    public static final class Broadcast {
        /** The broadcast ID. */
        @JsonProperty("id")
        public final String id;

        /** The draft name. */
        @JsonProperty("name")
        public final String name;

        /** The target segment ID. */
        @JsonProperty("segment_id")
        public final String segmentId;

        /** The verified sender. */
        @JsonProperty("from")
        public final String from;

        /** The email subject. */
        @JsonProperty("subject")
        public final String subject;

        /** Is draft, scheduled, queued, sent, or canceled. */
        @JsonProperty("status")
        public final String status;

        /** The optional topic scope. */
        @JsonProperty("topic_id")
        public final String topicId;

        /** The creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** The optional scheduled delivery timestamp. */
        @JsonProperty("scheduled_at")
        public final String scheduledAt;

        /** The optional send timestamp. */
        @JsonProperty("sent_at")
        public final String sentAt;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public Broadcast(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("segment_id") String segmentId,
                @JsonProperty("from") String from,
                @JsonProperty("subject") String subject,
                @JsonProperty("status") String status,
                @JsonProperty("topic_id") String topicId,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("scheduled_at") String scheduledAt,
                @JsonProperty("sent_at") String sentAt) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.segmentId = segmentId == null ? "" : segmentId;
            this.from = from == null ? "" : from;
            this.subject = subject == null ? "" : subject;
            this.status = status == null ? "" : status;
            this.topicId = topicId == null ? "" : topicId;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.scheduledAt = scheduledAt == null ? "" : scheduledAt;
            this.sentAt = sentAt == null ? "" : sentAt;
        }
    }

    /** Resend BroadcastPage result. */
    public static final class BroadcastPage {
        /** Records in provider order. */
        @JsonProperty("data")
        public final List<Broadcast> data;

        /** Whether another page is available. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Bind the wire fields for this result. */
        @JsonCreator
        public BroadcastPage(
                @JsonProperty("data") List<Broadcast> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
