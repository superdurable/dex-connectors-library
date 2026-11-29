// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Inputs and results for Resend Event queries. */
public final class EventModels {
    private EventModels() {}

    /** Selects an event type by ID or name. */
    public static final class GetEventInput {
        /** Identifier is the event ID or name. */
        @JsonProperty("identifier")
        public final String identifier;

        /** Construct GetEventInput from its wire fields. */
        @JsonCreator
        public GetEventInput(@JsonProperty("identifier") String identifier) {
            this.identifier = identifier == null ? "" : identifier;
        }
    }

    /** Selects one event type page. */
    public static final class ListEventsInput {
        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive event cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListEventsInput from its wire fields. */
        @JsonCreator
        public ListEventsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Contains an automation event type and its schema. */
    public static final class Event {
        /** ID is the event ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the event name. */
        @JsonProperty("name")
        public final String name;

        /** Schema maps payload keys to supported types. */
        @JsonProperty("schema")
        public final Map<String, String> schema;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** UpdatedAt is the optional update timestamp. */
        @JsonProperty("updated_at")
        public final String updatedAt;

        /** Construct Event from its wire fields. */
        @JsonCreator
        public Event(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("schema") Map<String, String> schema,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("updated_at") String updatedAt) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.schema = schema == null ? Collections.emptyMap() : schema;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.updatedAt = updatedAt == null ? "" : updatedAt;
        }
    }

    /** Contains one event type page. */
    public static final class EventPage {
        /** Data contains event type summaries. */
        @JsonProperty("data")
        public final List<Event> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct EventPage from its wire fields. */
        @JsonCreator
        public EventPage(
                @JsonProperty("data") List<Event> data, @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
