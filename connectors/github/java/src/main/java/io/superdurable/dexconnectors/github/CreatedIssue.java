// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Created issue metadata. Other branches echo the requested owner, repository, and title. */
public final class CreatedIssue {
    /** Requested GitHub repository owner. */
    public final String owner;
    /** Requested repository name. */
    public final String repository;
    /** Title returned by GitHub or the requested title on other branches. */
    public final String title;
    /** Issue number within the repository. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long number;
    /** Numeric GitHub REST issue ID. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long id;
    /** Global GitHub node ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nodeId;
    /** GitHub web URL when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** State reported by GitHub. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String state;
    /** UTC creation time. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp createdAt;
    /** Labels GitHub applied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;
    /** GitHub logins actually assigned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> assignees;

    /** Construct the typed value. */
    @JsonCreator
    public CreatedIssue(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("title") String title,
            @JsonProperty("number") long number,
            @JsonProperty("id") long id,
            @JsonProperty("nodeId") String nodeId,
            @JsonProperty("url") String url,
            @JsonProperty("state") String state,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("assignees") List<String> assignees) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.title = title == null ? "" : title;
        this.number = number;
        this.id = id;
        this.nodeId = nodeId == null ? "" : nodeId;
        this.url = url == null ? "" : url;
        this.state = state == null ? "" : state;
        this.createdAt = createdAt;
        this.labels = labels == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(labels));
        this.assignees = assignees == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(assignees));
    }
}
