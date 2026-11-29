// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update inbox draft in Resend. */
public final class UpdateInboxDraftFlow implements Flow<UpdateInboxDraftInput> {
    private final MutationStep<
                    UpdateInboxDraftInput,
                    UpdateInboxDraftInput,
                    InboxDraftReference,
                    UpdateInboxDraftResult>
            action;
    private final ReturnInboxDraftReference complete = new ReturnInboxDraftReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateInboxDraftFlow(Mutation<UpdateInboxDraftInput, InboxDraftReference> operation) {
        action =
                new MutationStep<
                        UpdateInboxDraftInput,
                        UpdateInboxDraftInput,
                        InboxDraftReference,
                        UpdateInboxDraftResult>(
                        ResourceUpdateSteps.newUpdateInboxDraftStep(
                                        "UpdateInboxDraft",
                                        UpdateInboxDraftInput.class,
                                        new StepAnnotations(
                                                "update-inbox-draft",
                                                "Resend",
                                                "Update inbox draft in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnInboxDraftReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateInboxDraft";
    }

    @Override
    public StepList<UpdateInboxDraftInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-inbox-draft group-label:"Resend"
    // dex:explanation text:"Return the InboxDraftReference result."
    public static final class ReturnInboxDraftReference implements Step<UpdateInboxDraftResult> {
        @Override
        public Class<UpdateInboxDraftResult> getInputType() {
            return UpdateInboxDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateInboxDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
