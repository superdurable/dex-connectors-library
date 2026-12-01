// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonAutoDetect;
import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Read the connected GitHub profile and its verified email. */
public final class GetAuthenticatedProfileFlow implements Flow<GetAuthenticatedProfileFlow.Request> {
    private final Query<GetAuthenticatedProfileInput, AuthenticatedProfile> operation;

    /** Bind the GitHub query when registering the Flow. */
    public GetAuthenticatedProfileFlow(Query<GetAuthenticatedProfileInput, AuthenticatedProfile> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubGetAuthenticatedProfile";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadGetAuthenticatedProfileStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    @JsonAutoDetect
    public static final class Request {
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Read the connected GitHub profile and its verified email."
    public static final class ReadGetAuthenticatedProfileStep implements Step<Request> {
        private final Query<GetAuthenticatedProfileInput, AuthenticatedProfile> operation;

        ReadGetAuthenticatedProfileStep(Query<GetAuthenticatedProfileInput, AuthenticatedProfile> operation) {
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
            QueryResult<AuthenticatedProfile> result = GitHubExampleOperations.read(
                    context, operation, new GetAuthenticatedProfileInput());
            if (!"profileLoaded".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub getAuthenticatedProfile selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
