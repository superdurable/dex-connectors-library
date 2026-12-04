// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Add one comment to a GitHub issue. */
public final class CreateIssueCommentInput {
    /** GitHub login that owns the repository. */
    public final String owner;
    /** Repository name without its owner. */
    public final String repository;
    /** Positive issue number within the repository. */
    public final long issueNumber;
    /** Nonblank Markdown within GitHub's 65,536-character limit, including a hidden read-back marker. */
    public final String body;

    /** Construct the typed value. */
    @JsonCreator
    public CreateIssueCommentInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("issueNumber") long issueNumber,
            @JsonProperty("body") String body) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.issueNumber = issueNumber;
        this.body = body == null ? "" : body;
    }
}
