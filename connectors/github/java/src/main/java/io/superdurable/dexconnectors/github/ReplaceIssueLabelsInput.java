// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Replace the complete set of labels on one existing GitHub issue. */
public final class ReplaceIssueLabelsInput {
    /** GitHub login that owns the repository. */
    public final String owner;
    /** Repository name without its owner. */
    public final String repository;
    /** Positive issue number within the repository. */
    public final long issueNumber;
    /** Up to 100 label names, each 1 to 50 characters after trimming. Empty clears every label. */
    public final List<String> labels;

    /** Construct the typed value. */
    @JsonCreator
    public ReplaceIssueLabelsInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("issueNumber") long issueNumber,
            @JsonProperty("labels") List<String> labels) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.issueNumber = issueNumber;
        this.labels = labels == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(labels));
    }
}
