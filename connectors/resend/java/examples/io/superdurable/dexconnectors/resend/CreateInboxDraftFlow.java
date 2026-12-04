// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteModels.*;
import io.superdurable.dexconnectors.resend.InboxMessageWriteSteps.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.InboxDraftReference;
import io.superdurable.dexconnectors.sdk.*;

/** Create inbox draft in Resend. */
public final class CreateInboxDraftFlow implements Flow<CreateInboxDraftInput> {
    private final MutationStep<
                    CreateInboxDraftInput,
                    CreateInboxDraftInput,
                    InboxDraftReference,
                    CreateInboxDraftResult>
            action;
    private final ReturnInboxDraftReference complete = new ReturnInboxDraftReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public CreateInboxDraftFlow(Mutation<CreateInboxDraftInput, InboxDraftReference> operation) {
        action =
                new MutationStep<
                        CreateInboxDraftInput,
                        CreateInboxDraftInput,
                        InboxDraftReference,
                        CreateInboxDraftResult>(
                        InboxMessageWriteSteps.newCreateInboxDraftStep(
                                        "CreateInboxDraft",
                                        CreateInboxDraftInput.class,
                                        new StepAnnotations(
                                                "create-inbox-draft",
                                                "Resend",
                                                "Create inbox draft in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("created", ReturnInboxDraftReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendCreateInboxDraft";
    }

    @Override
    public StepList<CreateInboxDraftInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:create-inbox-draft group-label:"Resend"
    // dex:explanation text:"Return the InboxDraftReference result."
    public static final class ReturnInboxDraftReference implements Step<CreateInboxDraftResult> {
        @Override
        public Class<CreateInboxDraftResult> getInputType() {
            return CreateInboxDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateInboxDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
