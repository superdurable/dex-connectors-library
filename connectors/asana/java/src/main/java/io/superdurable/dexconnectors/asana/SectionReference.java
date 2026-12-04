// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** SectionReference identifies a section of a project. */
public final class SectionReference {
    /** ID is the section's gid. */
    @JsonProperty("id")
    public final String id;

    /** Name is the section name, such as Approved. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct SectionReference from its wire fields. */
    @JsonCreator
    public SectionReference(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
