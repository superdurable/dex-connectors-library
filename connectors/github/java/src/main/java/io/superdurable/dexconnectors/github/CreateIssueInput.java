// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Create one GitHub issue. */
public final class CreateIssueInput {
    /** GitHub login that owns the repository. */
    public final String owner;
    /** Repository name without its owner. */
    public final String repository;
    /** Single-line title with at most 256 Unicode characters after trimming. */
    public final String title;
    /** Markdown body within GitHub's 65,536-character limit, including a hidden read-back marker. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String body;
    /** Up to 100 label names of at most 50 characters each. GitHub requires push access to apply them. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;
    /** Up to 10 GitHub logins. GitHub requires push access to assign them. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> assignees;

    /** Construct the typed value. */
    @JsonCreator
    public CreateIssueInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("title") String title,
            @JsonProperty("body") String body,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("assignees") List<String> assignees) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.title = title == null ? "" : title;
        this.body = body == null ? "" : body;
        this.labels = labels == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(labels));
        this.assignees = assignees == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(assignees));
    }
}
