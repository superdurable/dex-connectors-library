// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.freshbooks.FreshBooksInvoices.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected invoice. */
public final class GetInvoiceFlow implements Flow<GetInvoiceInput> {
    private final QueryStep<GetInvoiceInput, GetInvoiceInput, Invoice, GetInvoiceResult> query;
    private final ReturnInvoice complete = new ReturnInvoice();

    /** Bind the FreshBooks query when the Worker registers this Flow. */
    public GetInvoiceFlow(Query<GetInvoiceInput, Invoice> operation) {
        query =
                new QueryStep<GetInvoiceInput, GetInvoiceInput, Invoice, GetInvoiceResult>(
                        FreshBooksInvoices.newGetInvoiceStep(
                                        "GetInvoice",
                                        GetInvoiceInput.class,
                                        new StepAnnotations(
                                                "invoices",
                                                "Invoices",
                                                "Read the selected invoice."),
                                        operation,
                                        new ConnectionRef("freshbooks", "freshbooks"),
                                        input -> input)
                                .branch("found", ReturnInvoice.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFreshBooksGetInvoice";
    }

    @Override
    public StepList<GetInvoiceInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:invoices group-label:"Invoices"
    // dex:explanation text:"Return the selected invoice fields."
    public static final class ReturnInvoice implements Step<GetInvoiceResult> {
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
