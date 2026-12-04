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

/** Read commits for the repository and time window. */
public final class ListCommitsFlow implements Flow<ListCommitsFlow.Request> {
    private final Query<ListCommitsInput, CommitPage> operation;

    /** Bind the GitHub query when registering the Flow. */
    public ListCommitsFlow(Query<ListCommitsInput, CommitPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubListCommits";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListCommitsStep(operation));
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
        public String since;
        /** Inclusive RFC 3339 window end. */
        public String until;
        /** Optional repository path. */
        public String path;
        /** Optional branch, tag, or commit. */
        public String ref;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Read commits for the repository and time window."
    public static final class ReadListCommitsStep implements Step<Request> {
        private final Query<ListCommitsInput, CommitPage> operation;

        ReadListCommitsStep(Query<ListCommitsInput, CommitPage> operation) {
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
            ListCommitsInput request;
            try {
                request = new ListCommitsInput(input.owner, input.repository,
                        GitHubExampleOperations.timestamp(input.since), GitHubExampleOperations.timestamp(input.until),
                        input.path, input.ref, GitHubExampleOperations.number(input.pageSize), GitHubExampleOperations.number(input.page));
            } catch (IllegalArgumentException invalidTimestamp) {
                return StepDecision.forceFail("GitHub time filters must use RFC 3339");
            }
            QueryResult<CommitPage> result = GitHubExampleOperations.read(
                    context, operation, request);
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub listCommits selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
