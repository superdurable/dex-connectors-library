// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed ObjectPage for Pipedrive CRM. */
public final class ObjectPage {
    /** Pipedrive object type. */
    public final String objectType;

    /** Records in provider order. */
    public final List<CRMObject> objects;

    /** Opaque continuation cursor, or blank on the last page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct a ObjectPage with blank optional values. */
    @JsonCreator
    public ObjectPage(
            @JsonProperty("objectType") String objectType,
            @JsonProperty("objects") List<CRMObject> objects,
            @JsonProperty("nextCursor") String nextCursor) {
        this.objectType = objectType == null ? "" : objectType;
        this.objects =
                objects == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(objects));
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
