// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;

/** Move a Jira issue using the recorded source and destination on every retry. */
public final class TransitionIssueFlow implements Flow<TransitionIssueFlow.TransitionRequest> {
    private static final String CONNECTION_NAME = "jira";
    private final Mutation<TransitionIssueInput, TransitionIssueOutput> operation;

    /** Bind this Flow to the example's static Jira connection. */
    public TransitionIssueFlow(Mutation<TransitionIssueInput, TransitionIssueOutput> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() {
        return "JavaJiraTransitionIssue";
    }

    @Override public StepList<TransitionRequest> getSteps() {
        return StepList.startStep(new MoveIssue(operation));
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input for the Jira workflow transition example. */
    public static final class TransitionRequest {
        /** Issue key or numeric Jira ID. */
        public String issueIdOrKey;

        /** Optional numeric workflow transition ID. */
        public String transitionId;

        /** Optional transition name, matched without case. */
        public String transitionName;

        /** Optional destination status name, matched without case. */
        public String destinationStatusName;

        /** Resolution name when Jira's transition screen accepts one. */
        public String resolutionName;

        /** Create an input for the Dex JSON decoder. */
        public TransitionRequest() {}
    }

    // dex:group group-id:jira-issues group-label:"Jira issues"
    // dex:explanation text:"Move a Jira issue using the recorded source and destination on every retry."
    public static final class MoveIssue implements Step<TransitionRequest> {
        private final Mutation<TransitionIssueInput, TransitionIssueOutput> operation;

        MoveIssue(Mutation<TransitionIssueInput, TransitionIssueOutput> operation) {
            this.operation = operation;
        }

        @Override public Class<TransitionRequest> getInputType() { return TransitionRequest.class; }

        @Override public StepOptions getStepOptions() {
            return JiraExampleSteps.stepOptions(operation.definition().getStepDefaults());
        }

        @Override public StepDecision execute(Context context, TransitionRequest input) {
            Call call = Call.forStep(context, new ConnectionRef("atlassian", CONNECTION_NAME),
                    operation.definition().getOperation(), operation.definition().getMaxSends());
            TransitionIssueInput request = new TransitionIssueInput(input.issueIdOrKey, input.transitionId,
                    input.transitionName, input.destinationStatusName, input.resolutionName);
            MutationResult<TransitionIssueOutput> result = JiraExampleSteps.run(operation, call, request);
            if (!"transitioned".equals(result.getBranch())) {
                return StepDecision.forceFail("Jira selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
