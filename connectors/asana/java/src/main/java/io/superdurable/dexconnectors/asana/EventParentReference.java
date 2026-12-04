// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** Container associated with an Asana task event. */
public final class EventParentReference {
    /** Asana gid of the parent. */
    @JsonProperty("id")
    public final String id;

    /** Type of the parent resource. */
    @JsonProperty("resourceType")
    public final String resourceType;

    /** Display name supplied by Asana, when available. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct the EventParentReference from its wire fields. */
    @JsonCreator
    public EventParentReference(
            @JsonProperty("id") String id,
            @JsonProperty("resourceType") String resourceType,
            @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.resourceType = resourceType == null ? "" : resourceType;
        this.name = name == null ? "" : name;
    }
}
