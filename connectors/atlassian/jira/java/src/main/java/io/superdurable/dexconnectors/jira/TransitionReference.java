// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A workflow transition and the issue status it leads to. */
public final class TransitionReference {
    /** Transition ID. */
    public final String id;
    /** Transition name. */
    public final String name;
    /** Status the transition leads to. */
    public final Issue.Status destinationStatus;

    /**
     * Create the wire-compatible TransitionReference value.
     *
     * @param id Transition ID.
     * @param name Transition name.
     * @param destinationStatus Status the transition leads to.
     */
    @JsonCreator
    public TransitionReference(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("destinationStatus") Issue.Status destinationStatus) {
        this.id = JiraIssueWire.optionalText(id);
        this.name = JiraIssueWire.optionalText(name);
        this.destinationStatus = destinationStatus == null ? new Issue.Status("", "", "") : destinationStatus;
    }
}
