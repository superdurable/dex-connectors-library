// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.List;

/** Search for Jira issues and return one page and its continuation. */
public final class SearchIssuesFlow implements Flow<SearchIssuesFlow.Search> {
    private static final String CONNECTION_NAME = "jira";
    private final Query<SearchIssuesInput, SearchIssuesOutput> operation;

    /** Bind this Flow to the example's static Jira connection. */
    public SearchIssuesFlow(Query<SearchIssuesInput, SearchIssuesOutput> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() {
        return "JavaJiraSearchIssues";
    }

    @Override public StepList<Search> getSteps() {
        return StepList.startStep(new ReadSearch(operation));
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input for the Jira search example. */
    public static final class Search {
        /** Bounded Jira Query Language search. */
        public String jql;

        /** Optional field IDs returned with the standard issue fields. */
        public List<String> additionalFields;

        /** Page size from 1 to 100. Zero selects 50. */
        public int pageSize;

        /** Continue the same query using the preceding result token. */
        public String nextPageToken;

        /** Create an input for the Dex JSON decoder. */
        public Search() {}
    }

    // dex:group group-id:jira-issues group-label:"Jira issues"
    // dex:explanation text:"Search for Jira issues and return one page and its continuation."
    public static final class ReadSearch implements Step<Search> {
        private final Query<SearchIssuesInput, SearchIssuesOutput> operation;

        ReadSearch(Query<SearchIssuesInput, SearchIssuesOutput> operation) {
            this.operation = operation;
        }

        @Override public Class<Search> getInputType() { return Search.class; }

        @Override public StepOptions getStepOptions() {
            return JiraExampleSteps.stepOptions(operation.definition().getStepDefaults());
        }

        @Override public StepDecision execute(Context context, Search input) {
            Call call = Call.forStep(context, new ConnectionRef("atlassian", CONNECTION_NAME),
                    operation.definition().getOperation(), 1);
            SearchIssuesInput request = new SearchIssuesInput(null, input.jql, input.additionalFields, input.pageSize, input.nextPageToken);
            QueryResult<SearchIssuesOutput> result = JiraExampleSteps.run(operation, call, request);
            if (!"searched".equals(result.getBranch())) {
                return StepDecision.forceFail("Jira selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
