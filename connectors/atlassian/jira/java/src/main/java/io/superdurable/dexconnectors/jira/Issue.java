// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Jira issue fields shared by getIssue and searchIssues. */
public final class Issue {
    /** Numeric ID that survives a project move. */
    public final String id;
    /** Current human-readable Jira issue key. */
    public final String key;
    /** One-line issue title. */
    public final String summary;
    /** Current Jira workflow status. */
    public final Status status;
    /** Jira issue type. */
    public final TypeReference issueType;
    /** Project containing the issue. */
    public final ProjectReference project;
    /** Assigned account, when visible. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final AccountReference assignee;
    /** Reporting account, when visible. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final AccountReference reporter;
    /** Priority, when the project uses one. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final PriorityReference priority;
    /** Labels attached to the issue. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;
    /** Plain-text description returned by getIssue. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;
    /** Whether conversion stopped at 32767 characters. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isDescriptionTruncated;
    /** Creation time in UTC. */
    public final Rfc3339NanoTimestamp createdAt;
    /** Last change time in UTC. */
    public final Rfc3339NanoTimestamp updatedAt;
    /** Raw values for requested additional field IDs. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final Map<String, JsonNode> additionalFields;

    /**
     * Create the wire-compatible Issue value.
     *
     * @param id Numeric ID that survives a project move.
     * @param key Current human-readable Jira issue key.
     * @param summary One-line issue title.
     * @param status Current Jira workflow status.
     * @param issueType Jira issue type.
     * @param project Project containing the issue.
     * @param assignee Assigned account, when visible.
     * @param reporter Reporting account, when visible.
     * @param priority Priority, when the project uses one.
     * @param labels Labels attached to the issue.
     * @param description Plain-text description returned by getIssue.
     * @param isDescriptionTruncated Whether conversion stopped at 32767 characters.
     * @param createdAt Creation time in UTC.
     * @param updatedAt Last change time in UTC.
     * @param additionalFields Raw values for requested additional field IDs.
     */
    @JsonCreator
    public Issue(
            @JsonProperty("id") String id,
            @JsonProperty("key") String key,
            @JsonProperty("summary") String summary,
            @JsonProperty("status") Status status,
            @JsonProperty("issueType") TypeReference issueType,
            @JsonProperty("project") ProjectReference project,
            @JsonProperty("assignee") AccountReference assignee,
            @JsonProperty("reporter") AccountReference reporter,
            @JsonProperty("priority") PriorityReference priority,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("description") String description,
            @JsonProperty("isDescriptionTruncated") boolean isDescriptionTruncated,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("updatedAt") Rfc3339NanoTimestamp updatedAt,
            @JsonProperty("additionalFields") Map<String, JsonNode> additionalFields) {
        this.id = JiraIssueWire.optionalText(id);
        this.key = JiraIssueWire.optionalText(key);
        this.summary = JiraIssueWire.optionalText(summary);
        this.status = status == null ? new Status("", "", "") : status;
        this.issueType = issueType == null ? new TypeReference("", "", false) : issueType;
        this.project = project == null ? new ProjectReference("", "", "") : project;
        this.assignee = assignee;
        this.reporter = reporter;
        this.priority = priority;
        this.labels = JiraIssueWire.immutableList(labels);
        this.description = JiraIssueWire.optionalText(description);
        this.isDescriptionTruncated = isDescriptionTruncated;
        this.createdAt = createdAt == null ? Rfc3339NanoTimestamp.ZERO : createdAt;
        this.updatedAt = updatedAt == null ? Rfc3339NanoTimestamp.ZERO : updatedAt;
        this.additionalFields = additionalFields == null ? Collections.emptyMap() : Collections.unmodifiableMap(new LinkedHashMap<>(additionalFields));
    }

    /** Current workflow status. */
    public static final class Status {
        /** Stable status ID. */
        public final String id;
        /** Jira status name. */
        public final String name;
        /** Portable category key, when present. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String categoryKey;

        /**
         * Create the wire-compatible Status value.
         *
         * @param id Stable status ID.
         * @param name Jira status name.
         * @param categoryKey Portable category key, when present.
         */
        @JsonCreator
        public Status(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("categoryKey") String categoryKey) {
            this.id = JiraIssueWire.optionalText(id);
            this.name = JiraIssueWire.optionalText(name);
            this.categoryKey = JiraIssueWire.optionalText(categoryKey);
        }
    }

    /** A Jira issue type. */
    public static final class TypeReference {
        /** Numeric issue type ID. */
        public final String id;
        /** Issue type display name. */
        public final String name;
        /** Whether Jira treats this issue type as a subtask. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        public final boolean isSubtask;

        /**
         * Create the wire-compatible TypeReference value.
         *
         * @param id Numeric issue type ID.
         * @param name Issue type display name.
         * @param isSubtask Whether Jira treats this issue type as a subtask.
         */
        @JsonCreator
        public TypeReference(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("isSubtask") boolean isSubtask) {
            this.id = JiraIssueWire.optionalText(id);
            this.name = JiraIssueWire.optionalText(name);
            this.isSubtask = isSubtask;
        }
    }

    /** A Jira project. */
    public static final class ProjectReference {
        /** Stable numeric project ID. */
        public final String id;
        /** Current project key. */
        public final String key;
        /** Project display name. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String name;

        /**
         * Create the wire-compatible ProjectReference value.
         *
         * @param id Stable numeric project ID.
         * @param key Current project key.
         * @param name Project display name.
         */
        @JsonCreator
        public ProjectReference(
                @JsonProperty("id") String id,
                @JsonProperty("key") String key,
                @JsonProperty("name") String name) {
            this.id = JiraIssueWire.optionalText(id);
            this.key = JiraIssueWire.optionalText(key);
            this.name = JiraIssueWire.optionalText(name);
        }
    }

    /** An Atlassian account reference. */
    public static final class AccountReference {
        /** Account ID. */
        public final String accountId;
        /** Public account display name. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        public final String displayName;

        /**
         * Create the wire-compatible AccountReference value.
         *
         * @param accountId Account ID.
         * @param displayName Public account display name.
         */
        @JsonCreator
        public AccountReference(
                @JsonProperty("accountId") String accountId,
                @JsonProperty("displayName") String displayName) {
            this.accountId = JiraIssueWire.optionalText(accountId);
            this.displayName = JiraIssueWire.optionalText(displayName);
        }
    }

    /** Jira priority. */
    public static final class PriorityReference {
        /** Priority ID. */
        public final String id;
        /** Priority name. */
        public final String name;

        /**
         * Create the wire-compatible PriorityReference value.
         *
         * @param id Priority ID.
         * @param name Priority name.
         */
        @JsonCreator
        public PriorityReference(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name) {
            this.id = JiraIssueWire.optionalText(id);
            this.name = JiraIssueWire.optionalText(name);
        }
    }
}
