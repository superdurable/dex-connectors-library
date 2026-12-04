// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one invoice by its Chargebee ID. */
public final class GetInvoiceFlow implements Flow<GetInvoiceInput> {
    private final QueryStep<GetInvoiceInput, GetInvoiceInput, InvoiceStatus, GetInvoiceResult>
            query;
    private final ReturnInvoiceStatus complete = new ReturnInvoiceStatus();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public GetInvoiceFlow(Query<GetInvoiceInput, InvoiceStatus> operation) {
        query =
                new QueryStep<GetInvoiceInput, GetInvoiceInput, InvoiceStatus, GetInvoiceResult>(
                        ChargebeeSteps.newGetInvoiceStep(
                                        "GetInvoice",
                                        GetInvoiceInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "Read one invoice by its Chargebee ID."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("found", ReturnInvoiceStatus.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeGetInvoice";
    }

    @Override
    public StepList<GetInvoiceInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the getInvoice result."
    public static final class ReturnInvoiceStatus implements Step<GetInvoiceResult> {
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
