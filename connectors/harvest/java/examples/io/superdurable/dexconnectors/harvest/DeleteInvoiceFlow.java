// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the selected Harvest invoice. */
public final class DeleteInvoiceFlow implements Flow<DeleteInvoiceInput> {
    private final MutationStep<
                    DeleteInvoiceInput, DeleteInvoiceInput, DeletedInvoice, DeleteInvoiceResult>
            deletion;
    private final ReturnDeletedInvoice complete = new ReturnDeletedInvoice();

    /** Bind the Harvest deletion when the Worker registers this Flow. */
    public DeleteInvoiceFlow(Mutation<DeleteInvoiceInput, DeletedInvoice> operation) {
        deletion =
                new MutationStep<
                        DeleteInvoiceInput,
                        DeleteInvoiceInput,
                        DeletedInvoice,
                        DeleteInvoiceResult>(
                        HarvestSteps.newDeleteInvoiceStep(
                                        "DeleteInvoice",
                                        DeleteInvoiceInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Delete the selected Harvest invoice."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("deleted", ReturnDeletedInvoice.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestDeleteInvoice";
    }

    @Override
    public StepList<DeleteInvoiceInput> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the deleted resource ID."
    public static final class ReturnDeletedInvoice implements Step<DeleteInvoiceResult> {
        @Override
        public Class<DeleteInvoiceResult> getInputType() {
            return DeleteInvoiceResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteInvoiceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
