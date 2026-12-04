// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import java.util.List;

/** Read issues for the selected GitHub repository and filters. */
public final class ListIssuesFlow implements Flow<ListIssuesFlow.Request> {
    private final Query<ListIssuesInput, IssuePage> operation;

    /** Bind the GitHub query when registering the Flow. */
    public ListIssuesFlow(Query<ListIssuesInput, IssuePage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubListIssues";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListIssuesStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** GitHub repository owner's login. */
        public String owner;
        /** Repository name without the owner. */
        public String repository;
        /** One-based page number. */
        public Long page;
        /** Requested records per page. */
        public Long pageSize;
        /** Optional open, closed, or all filter. */
        public String state;
        /** Optional required labels. */
        public List<String> labels;
        /** Optional GitHub login of the issue creator. */
        public String creator;
        /** Optional RFC 3339 lower bound. */
        public String updatedSince;
        /** Maximum Unicode characters to return in each issue body. */
        public Long maxBodyCharacters;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Read issues for the selected GitHub repository and filters."
    public static final class ReadListIssuesStep implements Step<Request> {
        private final Query<ListIssuesInput, IssuePage> operation;

        ReadListIssuesStep(Query<ListIssuesInput, IssuePage> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return GitHubExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            ListIssuesInput request;
            try {
                request = new ListIssuesInput(input.owner, input.repository,
                        input.state, input.labels, input.creator, GitHubExampleOperations.timestamp(input.updatedSince),
                        GitHubExampleOperations.number(input.pageSize), GitHubExampleOperations.number(input.page),
                        GitHubExampleOperations.number(input.maxBodyCharacters));
            } catch (IllegalArgumentException invalidTimestamp) {
                return StepDecision.forceFail("GitHub time filters must use RFC 3339");
            }
            QueryResult<IssuePage> result = GitHubExampleOperations.read(
                    context, operation, request, GitHubExampleOperations.ISSUES_CONNECTION_NAME);
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub listIssues selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
