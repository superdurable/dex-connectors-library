// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.chargebee.ChargebeeSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one customer by its Chargebee ID. */
public final class GetCustomerFlow implements Flow<GetCustomerInput> {
    private final QueryStep<GetCustomerInput, GetCustomerInput, CustomerIdentity, GetCustomerResult>
            query;
    private final ReturnCustomerIdentity complete = new ReturnCustomerIdentity();

    /** Bind the Chargebee query when the Worker registers this Flow. */
    public GetCustomerFlow(Query<GetCustomerInput, CustomerIdentity> operation) {
        query =
                new QueryStep<
                        GetCustomerInput, GetCustomerInput, CustomerIdentity, GetCustomerResult>(
                        ChargebeeSteps.newGetCustomerStep(
                                        "GetCustomer",
                                        GetCustomerInput.class,
                                        new StepAnnotations(
                                                "chargebee",
                                                "Chargebee",
                                                "Read one customer by its Chargebee ID."),
                                        operation,
                                        new ConnectionRef("chargebee", "chargebee"),
                                        input -> input)
                                .branch("found", ReturnCustomerIdentity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaChargebeeGetCustomer";
    }

    @Override
    public StepList<GetCustomerInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:chargebee group-label:"Chargebee"
    // dex:explanation text:"Return the getCustomer result."
    public static final class ReturnCustomerIdentity implements Step<GetCustomerResult> {
        @Override
        public Class<GetCustomerResult> getInputType() {
            return GetCustomerResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCustomerResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
