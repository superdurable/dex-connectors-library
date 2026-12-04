// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed ListObjectsInput for Pipedrive CRM. */
public final class ListObjectsInput {
    /** Persons, organizations, or deals. */
    public final String objectType;

    /** Inclusive RFC 3339 updated-at time; blank omits the bound. */
    public final String updatedSince;

    /** Exclusive RFC 3339 updated-at time; blank omits the bound. */
    public final String updatedUntil;

    /** Optional owning Pipedrive user ID. */
    public final String ownerId;

    /** Optional organization ID for persons and deals. */
    public final String organizationId;

    /** Optional linked person ID for deals. */
    public final String personId;

    /** Optional pipeline ID for deals. */
    public final String pipelineId;

    /** Optional stage ID for deals. */
    public final String stageId;

    /** Optional status filters for deals. */
    public final List<String> statuses;

    /** Up to fifteen lowercase hexadecimal custom field keys. */
    public final List<String> customFieldKeys;

    /** Optional id, update_time, or add_time order. */
    public final String sortBy;

    /** Optional asc or desc order. */
    public final String sortDirection;

    /** Page size from 1 to 500, with zero selecting 25. */
    public final int limit;

    /** Opaque cursor from the previous page. */
    public final String cursor;

    /** Construct a ListObjectsInput with blank optional values. */
    @JsonCreator
    public ListObjectsInput(
            @JsonProperty("objectType") String objectType,
            @JsonProperty("updatedSince") String updatedSince,
            @JsonProperty("updatedUntil") String updatedUntil,
            @JsonProperty("ownerId") String ownerId,
            @JsonProperty("organizationId") String organizationId,
            @JsonProperty("personId") String personId,
            @JsonProperty("pipelineId") String pipelineId,
            @JsonProperty("stageId") String stageId,
            @JsonProperty("statuses") List<String> statuses,
            @JsonProperty("customFieldKeys") List<String> customFieldKeys,
            @JsonProperty("sortBy") String sortBy,
            @JsonProperty("sortDirection") String sortDirection,
            @JsonProperty("limit") int limit,
            @JsonProperty("cursor") String cursor) {
        this.objectType = objectType == null ? "" : objectType;
        this.updatedSince = updatedSince == null ? "" : updatedSince;
        this.updatedUntil = updatedUntil == null ? "" : updatedUntil;
        this.ownerId = ownerId == null ? "" : ownerId;
        this.organizationId = organizationId == null ? "" : organizationId;
        this.personId = personId == null ? "" : personId;
        this.pipelineId = pipelineId == null ? "" : pipelineId;
        this.stageId = stageId == null ? "" : stageId;
        this.statuses =
                statuses == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(statuses));
        this.customFieldKeys =
                customFieldKeys == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(customFieldKeys));
        this.sortBy = sortBy == null ? "" : sortBy;
        this.sortDirection = sortDirection == null ? "" : sortDirection;
        this.limit = limit;
        this.cursor = cursor == null ? "" : cursor;
    }
}
