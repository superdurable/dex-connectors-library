// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;

/** Add a plain-text Jira comment and check for an earlier write before resending. */
public final class AddCommentFlow implements Flow<AddCommentFlow.CommentRequest> {
    private static final String CONNECTION_NAME = "jira";
    private final Mutation<AddCommentInput, AddCommentOutput> operation;

    /** Bind this Flow to the example's static Jira connection. */
    public AddCommentFlow(Mutation<AddCommentInput, AddCommentOutput> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() {
        return "JavaJiraAddComment";
    }

    @Override public StepList<CommentRequest> getSteps() {
        return StepList.startStep(new WriteComment(operation));
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input for the Jira lookup example. */
    public static final class CommentRequest {
        /** Issue key or numeric Jira ID. */
        public String issueIdOrKey;

        /** Plain-text comment with up to 32767 characters. */
        public String body;

        /** Create an input for the Dex JSON decoder. */
        public CommentRequest() {}
    }

    // dex:group group-id:jira-issues group-label:"Jira issues"
    // dex:explanation text:"Add a plain-text Jira comment and check for an earlier write before resending."
    public static final class WriteComment implements Step<CommentRequest> {
        private final Mutation<AddCommentInput, AddCommentOutput> operation;

        WriteComment(Mutation<AddCommentInput, AddCommentOutput> operation) {
            this.operation = operation;
        }

        @Override public Class<CommentRequest> getInputType() { return CommentRequest.class; }

        @Override public StepOptions getStepOptions() {
            return JiraExampleSteps.stepOptions(operation.definition().getStepDefaults());
        }

        @Override public StepDecision execute(Context context, CommentRequest input) {
            Call call = Call.forStep(context, new ConnectionRef("atlassian", CONNECTION_NAME),
                    operation.definition().getOperation(), operation.definition().getMaxSends());
            AddCommentInput request = new AddCommentInput(input.issueIdOrKey, input.body);
            MutationResult<AddCommentOutput> result = JiraExampleSteps.run(operation, call, request);
            if (!"added".equals(result.getBranch())) {
                return StepDecision.forceFail("Jira selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
