// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Inputs and results for Resend ContactProperty queries. */
public final class ContactPropertyModels {
    private ContactPropertyModels() {}

    /** Selects a contact property. */
    public static final class GetContactPropertyInput {
        /** ID is the property ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetContactPropertyInput from its wire fields. */
        @JsonCreator
        public GetContactPropertyInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Selects a bounded property page. */
    public static final class ListContactPropertiesInput {
        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive property ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListContactPropertiesInput from its wire fields. */
        @JsonCreator
        public ListContactPropertiesInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Contains a typed property definition. */
    public static final class ContactProperty {
        /** ID is the stable provider property ID. */
        @JsonProperty("id")
        public final String id;

        /** Key is the contact property identifier. */
        @JsonProperty("key")
        public final String key;

        /** Type is string or number. */
        @JsonProperty("type")
        public final String type;

        /** FallbackValue is the provider's default string or number. */
        @JsonProperty("fallback_value")
        public final com.fasterxml.jackson.databind.JsonNode fallbackValue;

        /** Construct ContactProperty from its wire fields. */
        @JsonCreator
        public ContactProperty(
                @JsonProperty("id") String id,
                @JsonProperty("key") String key,
                @JsonProperty("type") String type,
                @JsonProperty("fallback_value")
                        com.fasterxml.jackson.databind.JsonNode fallbackValue) {
            this.id = id == null ? "" : id;
            this.key = key == null ? "" : key;
            this.type = type == null ? "" : type;
            this.fallbackValue = fallbackValue;
        }
    }

    /** Contains one property page. */
    public static final class ContactPropertyPage {
        /** Data contains property definitions. */
        @JsonProperty("data")
        public final List<ContactProperty> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct ContactPropertyPage from its wire fields. */
        @JsonCreator
        public ContactPropertyPage(
                @JsonProperty("data") List<ContactProperty> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
