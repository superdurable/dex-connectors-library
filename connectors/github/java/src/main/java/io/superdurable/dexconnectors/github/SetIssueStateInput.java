// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Set one existing GitHub issue to an absolute state. */
public final class SetIssueStateInput {
    /** GitHub login that owns the repository. */
    public final String owner;
    /** Repository name without its owner. */
    public final String repository;
    /** Positive issue number within the repository. */
    public final long issueNumber;
    /** Open or closed. Surrounding whitespace is ignored. */
    public final String state;
    /** Closed accepts completed or not_planned. Open accepts reopened. Empty uses GitHub's default. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String stateReason;

    /** Construct the typed value. */
    @JsonCreator
    public SetIssueStateInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("issueNumber") long issueNumber,
            @JsonProperty("state") String state,
            @JsonProperty("stateReason") String stateReason) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.issueNumber = issueNumber;
        this.state = state == null ? "" : state;
        this.stateReason = stateReason == null ? "" : stateReason;
    }
}
