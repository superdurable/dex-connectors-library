// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest invoice. */
public final class UpdateInvoiceFlow implements Flow<UpdateInvoiceInput> {
    private final MutationStep<
                    UpdateInvoiceInput, UpdateInvoiceInput, InvoiceRecord, UpdateInvoiceResult>
            update;
    private final ReturnUpdateInvoiceRecord complete = new ReturnUpdateInvoiceRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateInvoiceFlow(Mutation<UpdateInvoiceInput, InvoiceRecord> operation) {
        update =
                new MutationStep<
                        UpdateInvoiceInput, UpdateInvoiceInput, InvoiceRecord, UpdateInvoiceResult>(
                        HarvestSteps.newUpdateInvoiceStep(
                                        "UpdateInvoice",
                                        UpdateInvoiceInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest invoice."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateInvoiceRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateInvoice";
    }

    @Override
    public StepList<UpdateInvoiceInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateInvoiceRecord implements Step<UpdateInvoiceResult> {
        @Override
        public Class<UpdateInvoiceResult> getInputType() {
            return UpdateInvoiceResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateInvoiceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
