// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Select one bounded enhanced JQL search and a provider continuation. */
public final class SearchIssuesInput {
    /** Typed clauses escaped by the connector. Supply a filter or caller-built JQL. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final IssueSearchFilter filter;
    /** Application-owned JQL. Use IssueSearchFilter.quoteJqlString for interpolated values. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String jql;
    /** Up to 20 additional Jira field IDs. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> additionalFields;
    /** Page size from 1 to 100. Zero selects 50. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int pageSize;
    /** Continuation returned by the previous search with the same criteria. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextPageToken;

    /**
     * Create the wire-compatible SearchIssuesInput value.
     *
     * @param filter Typed clauses escaped by the connector. Supply a filter or caller-built JQL.
     * @param jql Application-owned JQL. Use IssueSearchFilter.quoteJqlString for interpolated values.
     * @param additionalFields Up to 20 additional Jira field IDs.
     * @param pageSize Page size from 1 to 100. Zero selects 50.
     * @param nextPageToken Continuation returned by the previous search with the same criteria.
     */
    @JsonCreator
    public SearchIssuesInput(
            @JsonProperty("filter") IssueSearchFilter filter,
            @JsonProperty("jql") String jql,
            @JsonProperty("additionalFields") List<String> additionalFields,
            @JsonProperty("pageSize") int pageSize,
            @JsonProperty("nextPageToken") String nextPageToken) {
        this.filter = filter;
        this.jql = JiraIssueWire.optionalText(jql);
        this.additionalFields = JiraIssueWire.immutableList(additionalFields);
        this.pageSize = pageSize;
        this.nextPageToken = JiraIssueWire.optionalText(nextPageToken);
    }
}
