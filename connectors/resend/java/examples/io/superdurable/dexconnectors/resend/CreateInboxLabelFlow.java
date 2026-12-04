// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.CreateInboxLabelInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.CreateInboxLabelResult;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.InboxLabelReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create inbox label in Resend. */
public final class CreateInboxLabelFlow implements Flow<CreateInboxLabelInput> {
    private final MutationStep<
                    CreateInboxLabelInput,
                    CreateInboxLabelInput,
                    InboxLabelReference,
                    CreateInboxLabelResult>
            action;
    private final ReturnInboxLabelReference complete = new ReturnInboxLabelReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateInboxLabelFlow(Mutation<CreateInboxLabelInput, InboxLabelReference> operation) {
        action =
                new MutationStep<
                        CreateInboxLabelInput,
                        CreateInboxLabelInput,
                        InboxLabelReference,
                        CreateInboxLabelResult>(
                        ResourceCreationSteps.newCreateInboxLabelStep(
                                        "CreateInboxLabel",
                                        CreateInboxLabelInput.class,
                                        new StepAnnotations(
                                                "create-inbox-label",
                                                "Resend",
                                                "Create inbox label in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnInboxLabelReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateInboxLabel";
    }

    @Override
    public StepList<CreateInboxLabelInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-inbox-label group-label:"Resend"
    // dex:explanation text:"Return the InboxLabelReference result."
    public static final class ReturnInboxLabelReference implements Step<CreateInboxLabelResult> {
        @Override
        public Class<CreateInboxLabelResult> getInputType() {
            return CreateInboxLabelResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateInboxLabelResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
