// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;

/** Typed GetObjectInput for Pipedrive CRM. */
public final class GetObjectInput {
    /** Persons, organizations, or deals. */
    public final String objectType;

    /** Positive decimal record ID. */
    public final String objectId;

    /** Construct a GetObjectInput with blank optional values. */
    @JsonCreator
    public GetObjectInput(
            @JsonProperty("objectType") String objectType,
            @JsonProperty("objectId") String objectId) {
        this.objectType = objectType == null ? "" : objectType;
        this.objectId = objectId == null ? "" : objectId;
    }
}
