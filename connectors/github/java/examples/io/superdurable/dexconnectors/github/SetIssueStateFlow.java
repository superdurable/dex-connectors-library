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
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;

/** Close or reopen the selected GitHub issue. */
public final class SetIssueStateFlow implements Flow<SetIssueStateFlow.Request> {
    private final Mutation<SetIssueStateInput, UpdatedIssueState> operation;

    /** Bind the GitHub state update when registering the Flow. */
    public SetIssueStateFlow(Mutation<SetIssueStateInput, UpdatedIssueState> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubSetIssueState";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SetIssueStateStep(operation));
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
        /** Positive existing issue number. */
        public long issueNumber;
        /** Desired open or closed state. */
        public String state;
        /** Optional GitHub state reason. */
        public String stateReason;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Close or reopen the selected GitHub issue."
    public static final class SetIssueStateStep implements Step<Request> {
        private final Mutation<SetIssueStateInput, UpdatedIssueState> operation;

        SetIssueStateStep(Mutation<SetIssueStateInput, UpdatedIssueState> operation) {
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
            MutationResult<UpdatedIssueState> result = GitHubExampleOperations.write(
                    context, operation, new SetIssueStateInput(input.owner, input.repository, input.issueNumber, input.state, input.stateReason));
            if (!"updated".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub setUpdatedIssueState selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
