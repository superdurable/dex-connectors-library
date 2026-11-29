// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of clients. */
public final class ListClientsFlow implements Flow<ListClientsInput> {
    private final QueryStep<ListClientsInput, ListClientsInput, ClientPage, ListClientsResult>
            query;
    private final ReturnClientPage complete = new ReturnClientPage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListClientsFlow(Query<ListClientsInput, ClientPage> operation) {
        query =
                new QueryStep<ListClientsInput, ListClientsInput, ClientPage, ListClientsResult>(
                        HarvestSteps.newListClientsStep(
                                        "ListClients",
                                        ListClientsInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read one page of clients."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnClientPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListClients";
    }

    @Override
    public StepList<ListClientsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of clients."
    public static final class ReturnClientPage implements Step<ListClientsResult> {
        @Override
        public Class<ListClientsResult> getInputType() {
            return ListClientsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListClientsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
