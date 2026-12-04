// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of invoices. */
public final class ListInvoicesFlow implements Flow<ListInvoicesInput> {
    private final QueryStep<ListInvoicesInput, ListInvoicesInput, InvoicePage, ListInvoicesResult>
            query;
    private final ReturnInvoicePage complete = new ReturnInvoicePage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListInvoicesFlow(Query<ListInvoicesInput, InvoicePage> operation) {
        query =
                new QueryStep<
                        ListInvoicesInput, ListInvoicesInput, InvoicePage, ListInvoicesResult>(
                        HarvestSteps.newListInvoicesStep(
                                        "ListInvoices",
                                        ListInvoicesInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read one page of invoices."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnInvoicePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListInvoices";
    }

    @Override
    public StepList<ListInvoicesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of invoices."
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
