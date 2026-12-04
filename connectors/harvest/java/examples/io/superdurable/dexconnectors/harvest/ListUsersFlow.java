// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of users. */
public final class ListUsersFlow implements Flow<ListUsersInput> {
    private final QueryStep<ListUsersInput, ListUsersInput, UserPage, ListUsersResult> query;
    private final ReturnUserPage complete = new ReturnUserPage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListUsersFlow(Query<ListUsersInput, UserPage> operation) {
        query =
                new QueryStep<ListUsersInput, ListUsersInput, UserPage, ListUsersResult>(
                        HarvestSteps.newListUsersStep(
                                        "ListUsers",
                                        ListUsersInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read one page of users."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnUserPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListUsers";
    }

    @Override
    public StepList<ListUsersInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of users."
    public static final class ReturnUserPage implements Step<ListUsersResult> {
        @Override
        public Class<ListUsersResult> getInputType() {
            return ListUsersResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListUsersResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
