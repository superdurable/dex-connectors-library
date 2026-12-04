// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/**
 * ListTasksInput selects one page of tasks. Set exactly one of ProjectID and SectionID, and at most
 * one of IsIncompleteOnly and CompletedSince.
 */
public final class ListTasksInput {
    /** ProjectID lists the tasks of this project gid. */
    @JsonProperty("projectId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String projectId;

    /** SectionID lists the tasks of this section gid. */
    @JsonProperty("sectionId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String sectionId;

    /** IsIncompleteOnly lists only incomplete tasks. */
    @JsonProperty("isIncompleteOnly")
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isIncompleteOnly;

    /** CompletedSince lists incomplete tasks plus tasks completed at or after this time. */
    @JsonProperty("completedSince")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp completedSince;

    /**
     * ModifiedSince lists only tasks that changed at or after this time. Asana counts assigning,
     * renaming, completing, commenting on, or adding the task to a project as a change.
     */
    @JsonProperty("modifiedSince")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp modifiedSince;

    /** PageSize is the number of tasks to request, 1 to 100; zero requests 50. */
    @JsonProperty("pageSize")
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;

    /**
     * Offset continues a previous list with the same filters; blank reads the first page. Asana
     * expires offset tokens after some time.
     */
    @JsonProperty("offset")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String offset;

    /** Construct ListTasksInput from its wire fields. */
    @JsonCreator
    public ListTasksInput(
            @JsonProperty("projectId") String projectId,
            @JsonProperty("sectionId") String sectionId,
            @JsonProperty("isIncompleteOnly") boolean isIncompleteOnly,
            @JsonProperty("completedSince") Rfc3339NanoTimestamp completedSince,
            @JsonProperty("modifiedSince") Rfc3339NanoTimestamp modifiedSince,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("offset") String offset) {
        this.projectId = projectId == null ? "" : projectId;
        this.sectionId = sectionId == null ? "" : sectionId;
        this.isIncompleteOnly = isIncompleteOnly;
        this.completedSince = completedSince;
        this.modifiedSince = modifiedSince;
        this.pageSize = pageSize;
        this.offset = offset == null ? "" : offset;
    }
}
