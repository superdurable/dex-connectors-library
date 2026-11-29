// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete webhook from Resend. */
public final class DeleteWebhookFlow implements Flow<DeleteWebhookInput> {
    private final MutationStep<
                    DeleteWebhookInput, DeleteWebhookInput, DeletedWebhook, DeleteWebhookResult>
            deletion;
    private final ReturnDeletedWebhook complete = new ReturnDeletedWebhook();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteWebhookFlow(Mutation<DeleteWebhookInput, DeletedWebhook> operation) {
        deletion =
                new MutationStep<
                        DeleteWebhookInput,
                        DeleteWebhookInput,
                        DeletedWebhook,
                        DeleteWebhookResult>(
                        ResourceDeletionSteps.newDeleteWebhookStep(
                                        "DeleteWebhook",
                                        DeleteWebhookInput.class,
                                        new StepAnnotations(
                                                "delete-webhook",
                                                "Resend",
                                                "Delete webhook from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedWebhook.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteWebhook";
    }

    @Override
    public StepList<DeleteWebhookInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-webhook group-label:"Resend"
    // dex:explanation text:"Return the DeletedWebhook result."
    public static final class ReturnDeletedWebhook implements Step<DeleteWebhookResult> {
        @Override
        public Class<DeleteWebhookResult> getInputType() {
            return DeleteWebhookResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteWebhookResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
