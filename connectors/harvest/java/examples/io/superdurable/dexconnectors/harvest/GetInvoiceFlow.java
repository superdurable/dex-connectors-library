// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one invoice by Harvest ID. */
public final class GetInvoiceFlow implements Flow<GetInvoiceInput> {
    private final QueryStep<GetInvoiceInput, GetInvoiceInput, InvoiceRecord, GetInvoiceResult>
            query;
    private final ReturnInvoiceRecord complete = new ReturnInvoiceRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetInvoiceFlow(Query<GetInvoiceInput, InvoiceRecord> operation) {
        query =
                new QueryStep<GetInvoiceInput, GetInvoiceInput, InvoiceRecord, GetInvoiceResult>(
                        HarvestSteps.newGetInvoiceStep(
                                        "GetInvoice",
                                        GetInvoiceInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one invoice by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnInvoiceRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetInvoice";
    }

    @Override
    public StepList<GetInvoiceInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the invoice record."
    public static final class ReturnInvoiceRecord implements Step<GetInvoiceResult> {
        @Override
        public Class<GetInvoiceResult> getInputType() {
            return GetInvoiceResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetInvoiceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
