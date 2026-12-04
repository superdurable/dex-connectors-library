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

/** Replace the complete label set on the selected GitHub issue. */
public final class ReplaceIssueLabelsFlow implements Flow<ReplaceIssueLabelsFlow.Request> {
    private final Mutation<ReplaceIssueLabelsInput, ReplacedIssueLabels> operation;

    /** Bind the GitHub state update when registering the Flow. */
    public ReplaceIssueLabelsFlow(Mutation<ReplaceIssueLabelsInput, ReplacedIssueLabels> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaGitHubReplaceIssueLabels";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReplaceIssueLabelsStep(operation));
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
        /** Complete replacement label set. An empty list clears all labels. */
        public java.util.List<String> labels;
    }

    // dex:group group-id:github group-label:"GitHub"
    // dex:explanation text:"Replace the complete label set on the selected GitHub issue."
    public static final class ReplaceIssueLabelsStep implements Step<Request> {
        private final Mutation<ReplaceIssueLabelsInput, ReplacedIssueLabels> operation;

        ReplaceIssueLabelsStep(Mutation<ReplaceIssueLabelsInput, ReplacedIssueLabels> operation) {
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
            if (input.labels == null) return StepDecision.forceFail("Supply the complete GitHub label set");
            MutationResult<ReplacedIssueLabels> result = GitHubExampleOperations.write(
                    context, operation, new ReplaceIssueLabelsInput(input.owner, input.repository, input.issueNumber, input.labels));
            if (!"replaced".equals(result.getBranch())) {
                return StepDecision.forceFail("GitHub setReplacedIssueLabels selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
