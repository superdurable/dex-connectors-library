// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of contacts. */
public final class ListContactsFlow implements Flow<ListContactsInput> {
    private final QueryStep<ListContactsInput, ListContactsInput, ContactPage, ListContactsResult>
            query;
    private final ReturnContactPage complete = new ReturnContactPage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListContactsFlow(Query<ListContactsInput, ContactPage> operation) {
        query =
                new QueryStep<
                        ListContactsInput, ListContactsInput, ContactPage, ListContactsResult>(
                        HarvestSteps.newListContactsStep(
                                        "ListContacts",
                                        ListContactsInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read one page of contacts."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnContactPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListContacts";
    }

    @Override
    public StepList<ListContactsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of contacts."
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
