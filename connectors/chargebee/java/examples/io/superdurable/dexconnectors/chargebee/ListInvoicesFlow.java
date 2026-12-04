// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List a page of invoice metadata. */
public final class ListInvoicesFlow implements Flow<ListInvoicesInput> {
    private final QueryStep<ListInvoicesInput, ListInvoicesInput, InvoicePage, ListInvoicesResult>
            query;
    private final ReturnInvoicePage complete = new ReturnInvoicePage();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public ListInvoicesFlow(Query<ListInvoicesInput, InvoicePage> operation) {
        query =
                new QueryStep<
                        ListInvoicesInput, ListInvoicesInput, InvoicePage, ListInvoicesResult>(
                        ChargebeeSteps.newListInvoicesStep(
                                        "ListInvoices",
                                        ListInvoicesInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "List a page of invoice metadata."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("listed", ReturnInvoicePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeListInvoices";
    }

    @Override
    public StepList<ListInvoicesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the listInvoices result."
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
