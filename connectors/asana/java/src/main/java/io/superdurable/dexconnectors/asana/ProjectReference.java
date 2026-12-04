// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** ProjectReference identifies an Asana project. */
public final class ProjectReference {
    /** ID is the project's gid. */
    @JsonProperty("id")
    public final String id;

    /** Name is the project name. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct ProjectReference from its wire fields. */
    @JsonCreator
    public ProjectReference(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
