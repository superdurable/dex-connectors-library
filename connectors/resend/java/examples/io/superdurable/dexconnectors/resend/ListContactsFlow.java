// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List contacts from Resend. */
public final class ListContactsFlow implements Flow<ListContactsInput> {
    private final QueryStep<ListContactsInput, ListContactsInput, ContactPage, ListContactsResult>
            query;
    private final ReturnContactPage complete = new ReturnContactPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListContactsFlow(Query<ListContactsInput, ContactPage> operation) {
        query =
                new QueryStep<
                        ListContactsInput, ListContactsInput, ContactPage, ListContactsResult>(
                        ResendQueries.newListContactsStep(
                                        "ListContacts",
                                        ListContactsInput.class,
                                        new StepAnnotations(
                                                "list-contacts",
                                                "Resend contacts",
                                                "List contacts from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnContactPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListContacts";
    }

    @Override
    public StepList<ListContactsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-contacts group-label:"Resend contacts"
    // dex:explanation text:"Return the ContactPage result."
    public static final class ReturnContactPage implements Step<ListContactsResult> {
        @Override
        public Class<ListContactsResult> getInputType() {
            return ListContactsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListContactsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
