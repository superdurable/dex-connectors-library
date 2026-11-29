// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** WorkspaceReference identifies an Asana workspace or organization. */
public final class WorkspaceReference {
    /** ID is the workspace's gid. */
    @JsonProperty("id")
    public final String id;

    /** Name is the workspace name. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct WorkspaceReference from its wire fields. */
    @JsonCreator
    public WorkspaceReference(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
