// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select the Jira project this binding watches. Blank fields watch every browsable project. */
@JsonInclude(JsonInclude.Include.NON_EMPTY)
public final class IssueChangedTriggerConfiguration {
    /** Stable numeric project ID. Takes precedence over the project key. */
    public final String projectId;
    /** Uppercase project key used when the ID is blank. */
    public final String projectKey;
    /** Picker-provided display name. It does not affect polling. */
    public final String projectName;

    /**
     * Create the settings for a named Trigger binding.
     *
     * @param projectId numeric project ID or blank
     * @param projectKey uppercase project key or blank
     * @param projectName optional project display name
     */
    @JsonCreator
    public IssueChangedTriggerConfiguration(@JsonProperty("projectId") String projectId,
            @JsonProperty("projectKey") String projectKey, @JsonProperty("projectName") String projectName) {
        this.projectId = JiraIssueWire.optionalText(projectId);
        this.projectKey = JiraIssueWire.optionalText(projectKey);
        this.projectName = JiraIssueWire.optionalText(projectName);
        if (!this.projectId.isEmpty() && !JiraIssueWire.NUMERIC_ID.matcher(this.projectId).matches())
            throw new IllegalArgumentException("issueChanged projectId must be a numeric project ID");
        if (!this.projectKey.isEmpty() && !JiraIssueWire.PROJECT_KEY.matcher(this.projectKey).matches())
            throw new IllegalArgumentException("issueChanged projectKey must be an uppercase Jira project key");
    }

    String clause() {
        if (!projectId.isEmpty()) return "project = " + projectId + " AND ";
        return projectKey.isEmpty() ? "" : "project = " + JiraJql.quote(projectKey) + " AND ";
    }

    String identity() {
        if (!projectId.isEmpty()) return "id:" + projectId;
        return projectKey.isEmpty() ? "" : "key:" + projectKey;
    }
}
