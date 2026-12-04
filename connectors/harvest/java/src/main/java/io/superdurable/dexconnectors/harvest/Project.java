// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Project is a Harvest project identity, name, and active state. */
public final class Project {
    /** ID is the provider-assigned resource identity. */
    public final long id;

    /** Name is the resource display name. */
    public final String name;

    /** IsActive reports whether the project is active. */
    public final boolean isActive;

    /** Construct the Harvest Project value. */
    @JsonCreator
    public Project(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("isActive") boolean isActive) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.isActive = isActive;
    }
}
