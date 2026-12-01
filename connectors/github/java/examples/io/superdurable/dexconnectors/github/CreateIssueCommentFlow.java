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

/** Post an issue comment and look it up before repeating a possible send. */
public final class CreateIssueCommentFlow implements Flow<CreateIssueCommentFlow.Request> {
    private final Mutation<CreateIssueCommentInput, CreatedIssueComment> operation;

    /** Bind the GitHub state update when registering the Flow. */
    public CreateIssueCommentFlow(Mutation<CreateIssueCommentInput, CreatedIssueComment> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubCreateIssueComment";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new CreateIssueCommentStep(operation));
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
        /** Nonblank Markdown comment. */
        public String body;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Post an issue comment and look it up before repeating a possible send."
    public static final class CreateIssueCommentStep implements Step<Request> {
        private final Mutation<CreateIssueCommentInput, CreatedIssueComment> operation;

        CreateIssueCommentStep(Mutation<CreateIssueCommentInput, CreatedIssueComment> operation) {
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
            MutationResult<CreatedIssueComment> result = GitHubExampleOperations.write(
                    context, operation, new CreateIssueCommentInput(input.owner, input.repository, input.issueNumber, input.body));
            if (!"created".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub setCreatedIssueComment selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
