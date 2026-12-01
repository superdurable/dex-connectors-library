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

/** Public metadata for one GitHub repository. */
public final class Repository {
    /** Stable GitHub repository ID. */
    public final long id;
    /** Repository name without its owner. */
    public final String name;
    /** Repository name qualified by its GitHub owner. */
    public final String fullName;
    /** Public repository description, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;
    /** HTTP or HTTPS repository page, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String profileUrl;
    /** HTTP or HTTPS external project page, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String homepageUrl;
    /** Primary language reported by GitHub, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String language;
    /** Bounded topic names reported by GitHub. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> topics;
    /** Whether the repository is a fork. */
    public final boolean fork;
    /** Whether the repository is archived. */
    public final boolean archived;
    /** Whether GitHub has disabled the repository. */
    public final boolean disabled;
    /** Number of stars. */
    public final long stargazersCount;
    /** Number of forks. */
    public final long forksCount;
    /** Open issue count reported by GitHub. */
    public final long openIssuesCount;
    /** Repository creation time in UTC, when available. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp createdAt;
    /** Repository update time in UTC, when available. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp updatedAt;
    /** Last push time in UTC, when available. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp pushedAt;

    /** Construct the typed value. */
    @JsonCreator
    public Repository(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("fullName") String fullName,
            @JsonProperty("description") String description,
            @JsonProperty("profileUrl") String profileUrl,
            @JsonProperty("homepageUrl") String homepageUrl,
            @JsonProperty("language") String language,
            @JsonProperty("topics") List<String> topics,
            @JsonProperty("fork") boolean fork,
            @JsonProperty("archived") boolean archived,
            @JsonProperty("disabled") boolean disabled,
            @JsonProperty("stargazersCount") long stargazersCount,
            @JsonProperty("forksCount") long forksCount,
            @JsonProperty("openIssuesCount") long openIssuesCount,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("updatedAt") Rfc3339NanoTimestamp updatedAt,
            @JsonProperty("pushedAt") Rfc3339NanoTimestamp pushedAt) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.fullName = fullName == null ? "" : fullName;
        this.description = description == null ? "" : description;
        this.profileUrl = profileUrl == null ? "" : profileUrl;
        this.homepageUrl = homepageUrl == null ? "" : homepageUrl;
        this.language = language == null ? "" : language;
        this.topics = topics == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(topics));
        this.fork = fork;
        this.archived = archived;
        this.disabled = disabled;
        this.stargazersCount = stargazersCount;
        this.forksCount = forksCount;
        this.openIssuesCount = openIssuesCount;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
        this.pushedAt = pushedAt;
    }
}
