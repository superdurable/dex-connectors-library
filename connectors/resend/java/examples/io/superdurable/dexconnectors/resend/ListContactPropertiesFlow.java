// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactPropertyModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List contact properties from Resend. */
public final class ListContactPropertiesFlow implements Flow<ListContactPropertiesInput> {
    private final QueryStep<
                    ListContactPropertiesInput,
                    ListContactPropertiesInput,
                    ContactPropertyPage,
                    ListContactPropertiesResult>
            query;
    private final ReturnContactPropertyPage complete = new ReturnContactPropertyPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListContactPropertiesFlow(
            Query<ListContactPropertiesInput, ContactPropertyPage> operation) {
        query =
                new QueryStep<
                        ListContactPropertiesInput,
                        ListContactPropertiesInput,
                        ContactPropertyPage,
                        ListContactPropertiesResult>(
                        ResendQueries.newListContactPropertiesStep(
                                        "ListContactProperties",
                                        ListContactPropertiesInput.class,
                                        new StepAnnotations(
                                                "list-contact-properties",
                                                "Resend contact properties",
                                                "List contact properties from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnContactPropertyPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListContactProperties";
    }

    @Override
    public StepList<ListContactPropertiesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-contact-properties group-label:"Resend contact properties"
    // dex:explanation text:"Return the ContactPropertyPage result."
    public static final class ReturnContactPropertyPage
            implements Step<ListContactPropertiesResult> {
        @Override
        public Class<ListContactPropertiesResult> getInputType() {
            return ListContactPropertiesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListContactPropertiesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
