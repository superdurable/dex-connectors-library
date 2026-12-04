// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** An escaped, bounded Jira search. Set at least one clause. */
public final class IssueSearchFilter {
    /** Jira project keys. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> projectKeys;
    /** Names of matching issue types. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> issueTypeNames;
    /** Names of matching workflow statuses. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> statusNames;
    /** Portable category keys new, indeterminate, or done. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> statusCategories;
    /** Matching assignee account IDs. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> assigneeAccountIds;
    /** Whether to include unassigned issues. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean includesUnassigned;
    /** Match at least one of these labels. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;
    /** Phrase as Jira text search tokenizes it. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String summaryPhrase;
    /** One of createdDescending, updatedDescending, or createdAscending. Blank uses createdDescending. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String order;

    /**
     * Create the wire-compatible IssueSearchFilter value.
     *
     * @param projectKeys Jira project keys.
     * @param issueTypeNames Names of matching issue types.
     * @param statusNames Names of matching workflow statuses.
     * @param statusCategories Portable category keys new, indeterminate, or done.
     * @param assigneeAccountIds Matching assignee account IDs.
     * @param includesUnassigned Whether to include unassigned issues.
     * @param labels Match at least one of these labels.
     * @param summaryPhrase Phrase as Jira text search tokenizes it.
     * @param order One of createdDescending, updatedDescending, or createdAscending. Blank uses createdDescending.
     */
    @JsonCreator
    public IssueSearchFilter(
            @JsonProperty("projectKeys") List<String> projectKeys,
            @JsonProperty("issueTypeNames") List<String> issueTypeNames,
            @JsonProperty("statusNames") List<String> statusNames,
            @JsonProperty("statusCategories") List<String> statusCategories,
            @JsonProperty("assigneeAccountIds") List<String> assigneeAccountIds,
            @JsonProperty("includesUnassigned") boolean includesUnassigned,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("summaryPhrase") String summaryPhrase,
            @JsonProperty("order") String order) {
        this.projectKeys = JiraIssueWire.immutableList(projectKeys);
        this.issueTypeNames = JiraIssueWire.immutableList(issueTypeNames);
        this.statusNames = JiraIssueWire.immutableList(statusNames);
        this.statusCategories = JiraIssueWire.immutableList(statusCategories);
        this.assigneeAccountIds = JiraIssueWire.immutableList(assigneeAccountIds);
        this.includesUnassigned = includesUnassigned;
        this.labels = JiraIssueWire.immutableList(labels);
        this.summaryPhrase = JiraIssueWire.optionalText(summaryPhrase);
        this.order = JiraIssueWire.optionalText(order);
    }

    /**
     * Return the escaped JQL query.
     *
     * @return bounded JQL containing at least one filter clause
     * @throws IllegalArgumentException when the filter is empty or invalid
     */
    public String jql() {
        return JiraJql.filter(this);
    }

    /**
     * Quote a value for use as a JQL string literal.
     *
     * @param value text to interpolate as a value
     * @return the escaped double-quoted literal
     * @throws IllegalArgumentException for control characters, invalid UTF-8, or more than 1024 characters
     */
    public static String quoteJqlString(String value) {
        return JiraJql.quote(value);
    }
}
