// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one contact from Resend. */
public final class GetContactFlow implements Flow<GetContactInput> {
    private final QueryStep<GetContactInput, GetContactInput, Contact, GetContactResult> query;
    private final ReturnContact complete = new ReturnContact();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetContactFlow(Query<GetContactInput, Contact> operation) {
        query =
                new QueryStep<GetContactInput, GetContactInput, Contact, GetContactResult>(
                        ResendQueries.newGetContactStep(
                                        "GetContact",
                                        GetContactInput.class,
                                        new StepAnnotations(
                                                "get-contact",
                                                "Resend contacts",
                                                "Read one contact from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnContact.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetContact";
    }

    @Override
    public StepList<GetContactInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-contact group-label:"Resend contacts"
    // dex:explanation text:"Return the Contact result."
    public static final class ReturnContact implements Step<GetContactResult> {
        @Override
        public Class<GetContactResult> getInputType() {
            return GetContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
