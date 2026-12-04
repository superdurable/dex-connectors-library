// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest invoice. */
public final class CreateInvoiceFlow implements Flow<CreateInvoiceInput> {
    private final MutationStep<
                    CreateInvoiceInput, CreateInvoiceInput, InvoiceRecord, CreateInvoiceResult>
            creation;
    private final ReturnCreateInvoiceRecord complete = new ReturnCreateInvoiceRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateInvoiceFlow(Mutation<CreateInvoiceInput, InvoiceRecord> operation) {
        creation =
                new MutationStep<
                        CreateInvoiceInput, CreateInvoiceInput, InvoiceRecord, CreateInvoiceResult>(
                        HarvestSteps.newCreateInvoiceStep(
                                        "CreateInvoice",
                                        CreateInvoiceInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest invoice."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateInvoiceRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateInvoice";
    }

    @Override
    public StepList<CreateInvoiceInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateInvoiceRecord implements Step<CreateInvoiceResult> {
        @Override
        public Class<CreateInvoiceResult> getInputType() {
            return CreateInvoiceResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateInvoiceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
