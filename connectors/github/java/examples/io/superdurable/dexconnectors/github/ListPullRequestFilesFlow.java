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

/** Read the files changed by the selected GitHub pull request. */
public final class ListPullRequestFilesFlow implements Flow<ListPullRequestFilesFlow.Request> {
    private final Query<ListPullRequestFilesInput, PullRequestFilePage> operation;

    /** Bind the GitHub query when registering the Flow. */
    public ListPullRequestFilesFlow(Query<ListPullRequestFilesInput, PullRequestFilePage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubListPullRequestFiles";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListPullRequestFilesStep(operation));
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
        /** Positive pull request number. */
        public long number;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Read the files changed by the selected GitHub pull request."
    public static final class ReadListPullRequestFilesStep implements Step<Request> {
        private final Query<ListPullRequestFilesInput, PullRequestFilePage> operation;

        ReadListPullRequestFilesStep(Query<ListPullRequestFilesInput, PullRequestFilePage> operation) {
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
            ListPullRequestFilesInput request = new ListPullRequestFilesInput(input.owner, input.repository,
                    input.number, GitHubExampleOperations.number(input.pageSize), GitHubExampleOperations.number(input.page));
            QueryResult<PullRequestFilePage> result = GitHubExampleOperations.read(
                    context, operation, request);
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub listPullRequestFiles selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
