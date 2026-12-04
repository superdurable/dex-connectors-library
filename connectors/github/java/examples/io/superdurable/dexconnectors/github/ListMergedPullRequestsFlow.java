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

/** Read merged pull requests for the repository and time window. */
public final class ListMergedPullRequestsFlow implements Flow<ListMergedPullRequestsFlow.Request> {
    private final Query<ListMergedPullRequestsInput, MergedPullRequestPage> operation;

    /** Bind the GitHub query when registering the Flow. */
    public ListMergedPullRequestsFlow(Query<ListMergedPullRequestsInput, MergedPullRequestPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubListMergedPullRequests";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListMergedPullRequestsStep(operation));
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
        /** Inclusive RFC 3339 window start. */
        public String mergedAfter;
        /** Inclusive RFC 3339 window end. */
        public String mergedBefore;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Read merged pull requests for the repository and time window."
    public static final class ReadListMergedPullRequestsStep implements Step<Request> {
        private final Query<ListMergedPullRequestsInput, MergedPullRequestPage> operation;

        ReadListMergedPullRequestsStep(Query<ListMergedPullRequestsInput, MergedPullRequestPage> operation) {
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
            ListMergedPullRequestsInput request;
            try {
                request = new ListMergedPullRequestsInput(input.owner, input.repository,
                        GitHubExampleOperations.timestamp(input.mergedAfter), GitHubExampleOperations.timestamp(input.mergedBefore),
                        GitHubExampleOperations.number(input.pageSize), GitHubExampleOperations.number(input.page));
            } catch (IllegalArgumentException invalidTimestamp) {
                return StepDecision.forceFail("GitHub time filters must use RFC 3339");
            }
            QueryResult<MergedPullRequestPage> result = GitHubExampleOperations.read(
                    context, operation, request);
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub listMergedPullRequests selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
