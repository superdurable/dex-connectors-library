// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed SearchObjectsInput for Pipedrive CRM. */
public final class SearchObjectsInput {
    /** Persons, organizations, or deals. */
    public final String objectType;

    /** Search term from 2 to 255 characters, or one character for exact matching. */
    public final String term;

    /** Searchable fields; empty searches all applicable fields. */
    public final List<String> fields;

    /** Require a case-insensitive exact match. */
    public final boolean exactMatch;

    /** Optional organization filter for persons and deals. */
    public final String organizationId;

    /** Optional linked person ID for deals. */
    public final String personId;

    /** Optional status filters for deals. */
    public final List<String> statuses;

    /** Page size from 1 to 500, with zero selecting 25. */
    public final int limit;

    /** Opaque cursor from the previous page. */
    public final String cursor;

    /** Construct a SearchObjectsInput with blank optional values. */
    @JsonCreator
    public SearchObjectsInput(
            @JsonProperty("objectType") String objectType,
            @JsonProperty("term") String term,
            @JsonProperty("fields") List<String> fields,
            @JsonProperty("exactMatch") boolean exactMatch,
            @JsonProperty("organizationId") String organizationId,
            @JsonProperty("personId") String personId,
            @JsonProperty("statuses") List<String> statuses,
            @JsonProperty("limit") int limit,
            @JsonProperty("cursor") String cursor) {
        this.objectType = objectType == null ? "" : objectType;
        this.term = term == null ? "" : term;
        this.fields =
                fields == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(fields));
        this.exactMatch = exactMatch;
        this.organizationId = organizationId == null ? "" : organizationId;
        this.personId = personId == null ? "" : personId;
        this.statuses =
                statuses == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(statuses));
        this.limit = limit;
        this.cursor = cursor == null ? "" : cursor;
    }
}
