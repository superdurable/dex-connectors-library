// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateInboxInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateInboxResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.InboxReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create inbox in Resend. */
public final class CreateInboxFlow implements Flow<CreateInboxInput> {
    private final MutationStep<
                    CreateInboxInput, CreateInboxInput, InboxReference, CreateInboxResult>
            action;
    private final ReturnInboxReference complete = new ReturnInboxReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateInboxFlow(Mutation<CreateInboxInput, InboxReference> operation) {
        action =
                new MutationStep<
                        CreateInboxInput, CreateInboxInput, InboxReference, CreateInboxResult>(
                        ResourceCreationSteps.newCreateInboxStep(
                                        "CreateInbox",
                                        CreateInboxInput.class,
                                        new StepAnnotations(
                                                "create-inbox",
                                                "Resend",
                                                "Create inbox in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnInboxReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateInbox";
    }

    @Override
    public StepList<CreateInboxInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-inbox group-label:"Resend"
    // dex:explanation text:"Return the InboxReference result."
    public static final class ReturnInboxReference implements Step<CreateInboxResult> {
        @Override
        public Class<CreateInboxResult> getInputType() {
            return CreateInboxResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateInboxResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
