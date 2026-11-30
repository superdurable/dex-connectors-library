// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.customerio.CustomerioSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Look up workspace customer IDs by email. */
public final class GetCustomersByEmailFlow
        implements Flow<GetCustomersByEmailFlow.GetCustomersByEmailRequest> {
    /** Look up workspace customer IDs by email. */
    public static final class GetCustomersByEmailRequest {
        /** email supplied at Flow start. */
        public String email;

        /** Construct a request for Dex JSON decoding. */
        public GetCustomersByEmailRequest() {}

        /** Bind the Flow start fields. */
        public GetCustomersByEmailRequest(String email) {
            this.email = email;
        }
    }

    private final QueryStep<
                    GetCustomersByEmailRequest,
                    GetCustomersByEmailInput,
                    CustomerLookupPage,
                    GetCustomersByEmailResult>
            query;
    private final ReturnCustomerLookupPage complete = new ReturnCustomerLookupPage();

    /** Bind the Customerio query when the Worker registers this Flow. */
    public GetCustomersByEmailFlow(Query<GetCustomersByEmailInput, CustomerLookupPage> operation) {
        query =
                new QueryStep<
                        GetCustomersByEmailRequest,
                        GetCustomersByEmailInput,
                        CustomerLookupPage,
                        GetCustomersByEmailResult>(
                        CustomerioSteps.newGetCustomersByEmailStep(
                                        "GetCustomersByEmail",
                                        GetCustomersByEmailRequest.class,
                                        new StepAnnotations(
                                                "customerio",
                                                "Customerio",
                                                "Look up workspace customer IDs by email."),
                                        operation,
                                        new ConnectionRef("customerio", "customerio"),
                                        input -> new GetCustomersByEmailInput(input.email))
                                .branch("found", ReturnCustomerLookupPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCustomerioGetCustomersByEmail";
    }

    @Override
    public StepList<GetCustomersByEmailRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:customerio group-label:"Customerio"
    // dex:explanation text:"Return the selected Customer.io result."
    public static final class ReturnCustomerLookupPage implements Step<GetCustomersByEmailResult> {
        @Override
        public Class<GetCustomersByEmailResult> getInputType() {
            return GetCustomersByEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCustomersByEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
