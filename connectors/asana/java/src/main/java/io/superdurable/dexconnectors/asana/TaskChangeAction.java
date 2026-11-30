// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.JsonProperty;

/** Action that produced an Asana task event. */
public enum TaskChangeAction {
    /** Added to a project, section or parent task. */
    @JsonProperty("added")
    ADDED,
    /** A task field changed. */
    @JsonProperty("changed")
    CHANGED,
    /** Removed from a project, section or parent task. */
    @JsonProperty("removed")
    REMOVED,
    /** Moved to the trash. */
    @JsonProperty("deleted")
    DELETED,
    /** Restored from the trash. */
    @JsonProperty("undeleted")
    UNDELETED;
}
