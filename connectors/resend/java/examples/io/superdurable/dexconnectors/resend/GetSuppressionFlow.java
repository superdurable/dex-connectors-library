// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get suppression from Resend. */
public final class GetSuppressionFlow implements Flow<GetSuppressionInput> {
    private final QueryStep<
                    GetSuppressionInput, GetSuppressionInput, Suppression, GetSuppressionResult>
            query;
    private final ReturnSuppression complete = new ReturnSuppression();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetSuppressionFlow(Query<GetSuppressionInput, Suppression> operation) {
        query =
                new QueryStep<
                        GetSuppressionInput,
                        GetSuppressionInput,
                        Suppression,
                        GetSuppressionResult>(
                        ResendQueries.newGetSuppressionStep(
                                        "GetSuppression",
                                        GetSuppressionInput.class,
                                        new StepAnnotations(
                                                "get-suppression",
                                                "Resend contacts",
                                                "Get suppression from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnSuppression.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetSuppression";
    }

    @Override
    public StepList<GetSuppressionInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-suppression group-label:"Resend contacts"
    // dex:explanation text:"Return the Suppression result."
    public static final class ReturnSuppression implements Step<GetSuppressionResult> {
        @Override
        public Class<GetSuppressionResult> getInputType() {
            return GetSuppressionResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSuppressionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
