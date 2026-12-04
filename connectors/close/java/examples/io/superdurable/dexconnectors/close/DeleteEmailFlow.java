// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Close email. */
public final class DeleteEmailFlow implements Flow<DeleteEmailFlow.DeleteEmailRequest> {
    /** Delete the selected Close email. */
    public static final class DeleteEmailRequest {
        /** EmailID identifies the activity. */
        public String emailId;
    }

    private final MutationStep<
                    DeleteEmailRequest, DeleteEmailInput, DeletedEmail, DeleteEmailResult>
            deletion;
    private final ReturnDeletedEmail complete = new ReturnDeletedEmail();

    /** Bind the Close deletion when the Worker registers this Flow. */
    public DeleteEmailFlow(Mutation<DeleteEmailInput, DeletedEmail> operation) {
        deletion =
                new MutationStep<
                        DeleteEmailRequest, DeleteEmailInput, DeletedEmail, DeleteEmailResult>(
                        CloseSteps.newDeleteEmailStep(
                                        "DeleteEmail",
                                        DeleteEmailRequest.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Delete the selected Close email."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> new DeleteEmailInput(input.emailId))
                                .branch("deleted", ReturnDeletedEmail.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseDeleteEmail";
    }

    @Override
    public StepList<DeleteEmailRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnDeletedEmail implements Step<DeleteEmailResult> {
        @Override
        public Class<DeleteEmailResult> getInputType() {
            return DeleteEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
