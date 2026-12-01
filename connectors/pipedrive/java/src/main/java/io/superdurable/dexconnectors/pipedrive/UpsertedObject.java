// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** The record confirmed by an upsert, or the duplicate identities that prevented a write. */
public final class UpsertedObject {
    /** Confirmed record, or an empty record on a non-success branch. */
    public final CRMObject object;

    /** Whether this attempt created the record. A later read-back returns false. */
    public final boolean created;

    /** IDs of records found when the identity was not unique. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> matchingIds;

    /** Restore a routed upsert result. */
    @JsonCreator
    public UpsertedObject(
            @JsonProperty("object") CRMObject object,
            @JsonProperty("created") boolean created,
            @JsonProperty("matchingIds") List<String> matchingIds) {
        this.object = object;
        this.created = created;
        this.matchingIds =
                matchingIds == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(matchingIds));
    }
}
