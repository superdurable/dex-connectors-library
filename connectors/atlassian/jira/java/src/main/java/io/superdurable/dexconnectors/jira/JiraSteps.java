// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Typed Dex Step factories for Jira Cloud. */
public final class JiraSteps {
    private JiraSteps() {}

    /** The routed searchIssues result. */
    public static final class SearchIssuesResult extends QueryResult<SearchIssuesOutput> {
        /**
         * Restore the routed result from Dex.
         *
         * @param branch selected operation branch
         * @param value decoded operation output
         * @param receipt provider observation associated with the call
         * @param failure classified failure when the branch carries one
         */
        @JsonCreator
        public SearchIssuesResult(@JsonProperty("branch") String branch, @JsonProperty("value") SearchIssuesOutput value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the searchIssues query to an application Step and Atlassian connection.
     *
     * @param <Input> application Step input type
     * @param stepType stable application Step name
     * @param inputType application Step input class
     * @param annotations Flow Definition metadata
     * @param operation Jira Query bound to a client
     * @param connection named Atlassian connection
     * @param mapInput maps application input to the Jira request
     * @return a builder for the Step's result branches and overrides
     */
    public static <Input> QueryStep.ConfigBuilder<Input, SearchIssuesInput, SearchIssuesOutput, SearchIssuesResult>
            newSearchIssuesStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<SearchIssuesInput, SearchIssuesOutput> operation, ConnectionRef connection, Function<Input, SearchIssuesInput> mapInput) {
        if (!"atlassian".equals(connection.getProvider())) throw new IllegalArgumentException("Jira provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, SearchIssuesResult::new);
    }

    /** The routed getIssue result. */
    public static final class GetIssueResult extends QueryResult<Issue> {
        /**
         * Restore the routed result from Dex.
         *
         * @param branch selected operation branch
         * @param value decoded operation output
         * @param receipt provider observation associated with the call
         * @param failure classified failure when the branch carries one
         */
        @JsonCreator
        public GetIssueResult(@JsonProperty("branch") String branch, @JsonProperty("value") Issue value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the getIssue query to an application Step and Atlassian connection.
     *
     * @param <Input> application Step input type
     * @param stepType stable application Step name
     * @param inputType application Step input class
     * @param annotations Flow Definition metadata
     * @param operation Jira Query bound to a client
     * @param connection named Atlassian connection
     * @param mapInput maps application input to the Jira request
     * @return a builder for the Step's result branches and overrides
     */
    public static <Input> QueryStep.ConfigBuilder<Input, GetIssueInput, Issue, GetIssueResult>
            newGetIssueStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetIssueInput, Issue> operation, ConnectionRef connection, Function<Input, GetIssueInput> mapInput) {
        if (!"atlassian".equals(connection.getProvider())) throw new IllegalArgumentException("Jira provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetIssueResult::new);
    }
}
