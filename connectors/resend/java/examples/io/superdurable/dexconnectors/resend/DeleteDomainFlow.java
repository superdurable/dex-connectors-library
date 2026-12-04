// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionModels.*;
import io.superdurable.dexconnectors.resend.ResourceDeletionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete domain from Resend. */
public final class DeleteDomainFlow implements Flow<DeleteDomainInput> {
    private final MutationStep<
                    DeleteDomainInput, DeleteDomainInput, DeletedDomain, DeleteDomainResult>
            deletion;
    private final ReturnDeletedDomain complete = new ReturnDeletedDomain();

    /** Bind the Resend deletion when the Worker registers this Flow. */
    public DeleteDomainFlow(Mutation<DeleteDomainInput, DeletedDomain> operation) {
        deletion =
                new MutationStep<
                        DeleteDomainInput, DeleteDomainInput, DeletedDomain, DeleteDomainResult>(
                        ResourceDeletionSteps.newDeleteDomainStep(
                                        "DeleteDomain",
                                        DeleteDomainInput.class,
                                        new StepAnnotations(
                                                "delete-domain",
                                                "Resend",
                                                "Delete domain from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedDomain.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendDeleteDomain";
    }

    @Override
    public StepList<DeleteDomainInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:delete-domain group-label:"Resend"
    // dex:explanation text:"Return the DeletedDomain result."
    public static final class ReturnDeletedDomain implements Step<DeleteDomainResult> {
        @Override
        public Class<DeleteDomainResult> getInputType() {
            return DeleteDomainResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteDomainResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
