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

/** Read one page of releases for the selected GitHub repository. */
public final class ListReleasesFlow implements Flow<ListReleasesFlow.Request> {
    private final Query<ListReleasesInput, ReleasePage> operation;

    /** Bind the GitHub query when registering the Flow. */
    public ListReleasesFlow(Query<ListReleasesInput, ReleasePage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubListReleases";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadListReleasesStep(operation));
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
        /** Requested releases per page. */
        public Long pageSize;
        /** Maximum Unicode characters to return in each release body. */
        public Long maxBodyCharacters;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Read one page of releases for the selected GitHub repository."
    public static final class ReadListReleasesStep implements Step<Request> {
        private final Query<ListReleasesInput, ReleasePage> operation;

        ReadListReleasesStep(Query<ListReleasesInput, ReleasePage> operation) {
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
            QueryResult<ReleasePage> result = GitHubExampleOperations.read(
                    context, operation, new ListReleasesInput(input.owner, input.repository, input.page == null ? 0 : input.page,
                            input.pageSize == null ? 0 : input.pageSize,
                            input.maxBodyCharacters == null ? 0 : input.maxBodyCharacters));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub listReleases selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
