// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateWebhookInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateWebhookResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.WebhookReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create webhook in Resend. */
public final class CreateWebhookFlow implements Flow<CreateWebhookInput> {
    private final MutationStep<
                    CreateWebhookInput, CreateWebhookInput, WebhookReference, CreateWebhookResult>
            action;
    private final ReturnWebhookReference complete = new ReturnWebhookReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateWebhookFlow(Mutation<CreateWebhookInput, WebhookReference> operation) {
        action =
                new MutationStep<
                        CreateWebhookInput,
                        CreateWebhookInput,
                        WebhookReference,
                        CreateWebhookResult>(
                        ResourceCreationSteps.newCreateWebhookStep(
                                        "CreateWebhook",
                                        CreateWebhookInput.class,
                                        new StepAnnotations(
                                                "create-webhook",
                                                "Resend",
                                                "Create webhook in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnWebhookReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateWebhook";
    }

    @Override
    public StepList<CreateWebhookInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-webhook group-label:"Resend"
    // dex:explanation text:"Return the WebhookReference result."
    public static final class ReturnWebhookReference implements Step<CreateWebhookResult> {
        @Override
        public Class<CreateWebhookResult> getInputType() {
            return CreateWebhookResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateWebhookResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
