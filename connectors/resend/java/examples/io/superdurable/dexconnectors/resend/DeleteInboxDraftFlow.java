// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete inbox draft from Resend. */
public final class DeleteInboxDraftFlow implements Flow<DeleteInboxDraftInput> {
    private final MutationStep<
                    DeleteInboxDraftInput,
                    DeleteInboxDraftInput,
                    DeletedInboxDraft,
                    DeleteInboxDraftResult>
            deletion;
    private final ReturnDeletedInboxDraft complete = new ReturnDeletedInboxDraft();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteInboxDraftFlow(Mutation<DeleteInboxDraftInput, DeletedInboxDraft> operation) {
        deletion =
                new MutationStep<
                        DeleteInboxDraftInput,
                        DeleteInboxDraftInput,
                        DeletedInboxDraft,
                        DeleteInboxDraftResult>(
                        ResourceDeletionSteps.newDeleteInboxDraftStep(
                                        "DeleteInboxDraft",
                                        DeleteInboxDraftInput.class,
                                        new StepAnnotations(
                                                "delete-inbox-draft",
                                                "Resend",
                                                "Delete inbox draft from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedInboxDraft.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteInboxDraft";
    }

    @Override
    public StepList<DeleteInboxDraftInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-inbox-draft group-label:"Resend"
    // dex:explanation text:"Return the DeletedInboxDraft result."
    public static final class ReturnDeletedInboxDraft implements Step<DeleteInboxDraftResult> {
        @Override
        public Class<DeleteInboxDraftResult> getInputType() {
            return DeleteInboxDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteInboxDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
