// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List segment contacts from Resend. */
public final class ListSegmentContactsFlow implements Flow<ListSegmentContactsInput> {
    private final QueryStep<
                    ListSegmentContactsInput,
                    ListSegmentContactsInput,
                    ContactPage,
                    ListSegmentContactsResult>
            query;
    private final ReturnContactPage complete = new ReturnContactPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListSegmentContactsFlow(Query<ListSegmentContactsInput, ContactPage> operation) {
        query =
                new QueryStep<
                        ListSegmentContactsInput,
                        ListSegmentContactsInput,
                        ContactPage,
                        ListSegmentContactsResult>(
                        ResendQueries.newListSegmentContactsStep(
                                        "ListSegmentContacts",
                                        ListSegmentContactsInput.class,
                                        new StepAnnotations(
                                                "list-segment-contacts",
                                                "Resend contacts",
                                                "List segment contacts from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnContactPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListSegmentContacts";
    }

    @Override
    public StepList<ListSegmentContactsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-segment-contacts group-label:"Resend contacts"
    // dex:explanation text:"Return the ContactPage result."
    public static final class ReturnContactPage implements Step<ListSegmentContactsResult> {
        @Override
        public Class<ListSegmentContactsResult> getInputType() {
            return ListSegmentContactsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSegmentContactsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
