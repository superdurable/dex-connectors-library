// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.okki.OkkiSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the customer field definitions in OKKI. */
public final class ListCustomerFieldsFlow implements Flow<ListCustomerFieldsInput> {
    private final QueryStep<
                    ListCustomerFieldsInput,
                    ListCustomerFieldsInput,
                    CustomerFields,
                    ListCustomerFieldsResult>
            query;
    private final ReturnCustomerFields complete = new ReturnCustomerFields();

    /** Bind the Okki query when the Worker registers this Flow. */
    public ListCustomerFieldsFlow(Query<ListCustomerFieldsInput, CustomerFields> operation) {
        query =
                new QueryStep<
                        ListCustomerFieldsInput,
                        ListCustomerFieldsInput,
                        CustomerFields,
                        ListCustomerFieldsResult>(
                        OkkiSteps.newListCustomerFieldsStep(
                                        "ListCustomerFields",
                                        ListCustomerFieldsInput.class,
                                        new StepAnnotations(
                                                "fields",
                                                "CustomerFields",
                                                "List the customer field definitions in OKKI."),
                                        operation,
                                        new ConnectionRef("okki", "okki"),
                                        input -> input)
                                .branch("listed", ReturnCustomerFields.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaOkkiListCustomerFields";
    }

    @Override
    public StepList<ListCustomerFieldsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:fields group-label:"CustomerFields"
    // dex:explanation text:"Return the field IDs, labels and types."
    public static final class ReturnCustomerFields implements Step<ListCustomerFieldsResult> {
        @Override
        public Class<ListCustomerFieldsResult> getInputType() {
            return ListCustomerFieldsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCustomerFieldsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
