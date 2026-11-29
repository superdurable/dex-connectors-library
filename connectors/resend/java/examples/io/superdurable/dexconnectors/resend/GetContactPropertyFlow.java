// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactPropertyModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get contact property from Resend. */
public final class GetContactPropertyFlow implements Flow<GetContactPropertyInput> {
    private final QueryStep<
                    GetContactPropertyInput,
                    GetContactPropertyInput,
                    ContactProperty,
                    GetContactPropertyResult>
            query;
    private final ReturnContactProperty complete = new ReturnContactProperty();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetContactPropertyFlow(Query<GetContactPropertyInput, ContactProperty> operation) {
        query =
                new QueryStep<
                        GetContactPropertyInput,
                        GetContactPropertyInput,
                        ContactProperty,
                        GetContactPropertyResult>(
                        ResendQueries.newGetContactPropertyStep(
                                        "GetContactProperty",
                                        GetContactPropertyInput.class,
                                        new StepAnnotations(
                                                "get-contact-property",
                                                "Resend contact properties",
                                                "Get contact property from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnContactProperty.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetContactProperty";
    }

    @Override
    public StepList<GetContactPropertyInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-contact-property group-label:"Resend contact properties"
    // dex:explanation text:"Return the ContactProperty result."
    public static final class ReturnContactProperty implements Step<GetContactPropertyResult> {
        @Override
        public Class<GetContactPropertyResult> getInputType() {
            return GetContactPropertyResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetContactPropertyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
