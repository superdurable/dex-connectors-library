// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Create one Jira issue by project key or ID and issue type name or ID. */
public final class CreateIssueInput {
    /** Uppercase project key when no project ID is supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String projectKey;
    /** Numeric project ID when no key is supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String projectId;
    /** Issue type name when no type ID is supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String issueTypeName;
    /** Numeric issue type ID when no name is supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String issueTypeId;
    /** One-line title of up to 255 characters. */
    public final String summary;
    /** Plain-text description of up to 32767 characters. Blank leaves it unset. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;
    /** Up to 50 labels without whitespace. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;
    /** Optional Atlassian account ID. Blank leaves the project default. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String assigneeAccountId;

    /**
     * Create the wire-compatible CreateIssueInput value.
     *
     * @param projectKey Uppercase project key when no project ID is supplied.
     * @param projectId Numeric project ID when no key is supplied.
     * @param issueTypeName Issue type name when no type ID is supplied.
     * @param issueTypeId Numeric issue type ID when no name is supplied.
     * @param summary One-line title of up to 255 characters.
     * @param description Plain-text description of up to 32767 characters. Blank leaves it unset.
     * @param labels Up to 50 labels without whitespace.
     * @param assigneeAccountId Optional Atlassian account ID. Blank leaves the project default.
     */
    @JsonCreator
    public CreateIssueInput(
            @JsonProperty("projectKey") String projectKey,
            @JsonProperty("projectId") String projectId,
            @JsonProperty("issueTypeName") String issueTypeName,
            @JsonProperty("issueTypeId") String issueTypeId,
            @JsonProperty("summary") String summary,
            @JsonProperty("description") String description,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("assigneeAccountId") String assigneeAccountId) {
        this.projectKey = JiraIssueWire.optionalText(projectKey);
        this.projectId = JiraIssueWire.optionalText(projectId);
        this.issueTypeName = JiraIssueWire.optionalText(issueTypeName);
        this.issueTypeId = JiraIssueWire.optionalText(issueTypeId);
        this.summary = JiraIssueWire.optionalText(summary);
        this.description = JiraIssueWire.optionalText(description);
        this.labels = JiraIssueWire.immutableList(labels);
        this.assigneeAccountId = JiraIssueWire.optionalText(assigneeAccountId);
    }
}
