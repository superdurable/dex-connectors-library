// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List a page of customer metadata. */
public final class ListCustomersFlow implements Flow<ListCustomersInput> {
    private final QueryStep<
                    ListCustomersInput, ListCustomersInput, CustomerPage, ListCustomersResult>
            query;
    private final ReturnCustomerPage complete = new ReturnCustomerPage();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public ListCustomersFlow(Query<ListCustomersInput, CustomerPage> operation) {
        query =
                new QueryStep<
                        ListCustomersInput, ListCustomersInput, CustomerPage, ListCustomersResult>(
                        ChargebeeSteps.newListCustomersStep(
                                        "ListCustomers",
                                        ListCustomersInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "List a page of customer metadata."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("listed", ReturnCustomerPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeListCustomers";
    }

    @Override
    public StepList<ListCustomersInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the listCustomers result."
    public static final class ReturnCustomerPage implements Step<ListCustomersResult> {
        @Override
        public Class<ListCustomersResult> getInputType() {
            return ListCustomersResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCustomersResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
