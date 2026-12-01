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

/** List the public repositories owned by the selected GitHub login. */
public final class ListPublicRepositoriesFlow implements Flow<ListPublicRepositoriesFlow.Request> {
    private final Query<ListPublicRepositoriesInput, PublicRepositories> operation;

    /** Bind the GitHub query when registering the Flow. */
    public ListPublicRepositoriesFlow(Query<ListPublicRepositoriesInput, PublicRepositories> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubListPublicRepositories";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListPublicRepositoriesStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** GitHub repository owner's login. */
        public String login;
        /** Maximum number of repositories. */
        public Long limit;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"List the public repositories owned by the selected GitHub login."
    public static final class ReadListPublicRepositoriesStep implements Step<Request> {
        private final Query<ListPublicRepositoriesInput, PublicRepositories> operation;

        ReadListPublicRepositoriesStep(Query<ListPublicRepositoriesInput, PublicRepositories> operation) {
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
            QueryResult<PublicRepositories> result = GitHubExampleOperations.read(
                    context, operation, new ListPublicRepositoriesInput(input.login, input.limit == null ? 0 : input.limit));
            if (!"repositoriesLoaded".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub listPublicRepositories selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
