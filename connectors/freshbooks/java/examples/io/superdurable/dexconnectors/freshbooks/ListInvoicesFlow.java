// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.freshbooks.FreshBooksInvoices.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of invoices for the selected accounting account. */
public final class ListInvoicesFlow implements Flow<ListInvoicesInput> {
    private final QueryStep<ListInvoicesInput, ListInvoicesInput, InvoicePage, ListInvoicesResult>
            query;
    private final ReturnInvoicePage complete = new ReturnInvoicePage();

    /** Bind the FreshBooks query when the Worker registers this Flow. */
    public ListInvoicesFlow(Query<ListInvoicesInput, InvoicePage> operation) {
        query =
                new QueryStep<
                        ListInvoicesInput, ListInvoicesInput, InvoicePage, ListInvoicesResult>(
                        FreshBooksInvoices.newListInvoicesStep(
                                        "ListInvoices",
                                        ListInvoicesInput.class,
                                        new StepAnnotations(
                                                "invoices",
                                                "Invoices",
                                                "Read one page of invoices for the selected accounting account."),
                                        operation,
                                        new ConnectionRef("freshbooks", "freshbooks"),
                                        input -> input)
                                .branch("listed", ReturnInvoicePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFreshBooksListInvoices";
    }

    @Override
    public StepList<ListInvoicesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:invoices group-label:"Invoices"
    // dex:explanation text:"Return the selected invoice fields."
    public static final class ReturnInvoicePage implements Step<ListInvoicesResult> {
        @Override
        public Class<ListInvoicesResult> getInputType() {
            return ListInvoicesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListInvoicesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
