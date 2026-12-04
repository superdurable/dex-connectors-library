// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List suppressions from Resend. */
public final class ListSuppressionsFlow implements Flow<ListSuppressionsInput> {
    private final QueryStep<
                    ListSuppressionsInput,
                    ListSuppressionsInput,
                    SuppressionPage,
                    ListSuppressionsResult>
            query;
    private final ReturnSuppressionPage complete = new ReturnSuppressionPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListSuppressionsFlow(Query<ListSuppressionsInput, SuppressionPage> operation) {
        query =
                new QueryStep<
                        ListSuppressionsInput,
                        ListSuppressionsInput,
                        SuppressionPage,
                        ListSuppressionsResult>(
                        ResendQueries.newListSuppressionsStep(
                                        "ListSuppressions",
                                        ListSuppressionsInput.class,
                                        new StepAnnotations(
                                                "list-suppressions",
                                                "Resend contacts",
                                                "List suppressions from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnSuppressionPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListSuppressions";
    }

    @Override
    public StepList<ListSuppressionsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-suppressions group-label:"Resend contacts"
    // dex:explanation text:"Return the SuppressionPage result."
    public static final class ReturnSuppressionPage implements Step<ListSuppressionsResult> {
        @Override
        public Class<ListSuppressionsResult> getInputType() {
            return ListSuppressionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSuppressionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
