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

/** Create a GitHub issue and look it up before repeating a possible send. */
public final class CreateIssueFlow implements Flow<CreateIssueFlow.Request> {
    private final Mutation<CreateIssueInput, CreatedIssue> operation;

    /** Bind the GitHub state update when registering the Flow. */
    public CreateIssueFlow(Mutation<CreateIssueInput, CreatedIssue> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubCreateIssue";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new CreateIssueStep(operation));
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
        /** Single-line issue title. */
        public String title;
        /** Optional Markdown body. */
        public String body;
        /** Optional issue labels. */
        public java.util.List<String> labels;
        /** Optional assignees as GitHub logins. */
        public java.util.List<String> assignees;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Create a GitHub issue and look it up before repeating a possible send."
    public static final class CreateIssueStep implements Step<Request> {
        private final Mutation<CreateIssueInput, CreatedIssue> operation;

        CreateIssueStep(Mutation<CreateIssueInput, CreatedIssue> operation) {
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
            MutationResult<CreatedIssue> result = GitHubExampleOperations.write(
                    context, operation, new CreateIssueInput(input.owner, input.repository, input.title, input.body, input.labels, input.assignees));
            if (!"created".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub setCreatedIssue selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
