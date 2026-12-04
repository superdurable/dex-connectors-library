// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update webhook in Resend. */
public final class UpdateWebhookFlow implements Flow<UpdateWebhookInput> {
    private final MutationStep<
                    UpdateWebhookInput, UpdateWebhookInput, WebhookReference, UpdateWebhookResult>
            action;
    private final ReturnWebhookReference complete = new ReturnWebhookReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateWebhookFlow(Mutation<UpdateWebhookInput, WebhookReference> operation) {
        action =
                new MutationStep<
                        UpdateWebhookInput,
                        UpdateWebhookInput,
                        WebhookReference,
                        UpdateWebhookResult>(
                        ResourceUpdateSteps.newUpdateWebhookStep(
                                        "UpdateWebhook",
                                        UpdateWebhookInput.class,
                                        new StepAnnotations(
                                                "update-webhook",
                                                "Resend",
                                                "Update webhook in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnWebhookReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateWebhook";
    }

    @Override
    public StepList<UpdateWebhookInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-webhook group-label:"Resend"
    // dex:explanation text:"Return the WebhookReference result."
    public static final class ReturnWebhookReference implements Step<UpdateWebhookResult> {
        @Override
        public Class<UpdateWebhookResult> getInputType() {
            return UpdateWebhookResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateWebhookResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
