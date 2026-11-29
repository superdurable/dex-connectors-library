// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one user by Harvest ID. */
public final class GetUserFlow implements Flow<GetUserInput> {
    private final QueryStep<GetUserInput, GetUserInput, UserRecord, GetUserResult> query;
    private final ReturnUserRecord complete = new ReturnUserRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetUserFlow(Query<GetUserInput, UserRecord> operation) {
        query =
                new QueryStep<GetUserInput, GetUserInput, UserRecord, GetUserResult>(
                        HarvestSteps.newGetUserStep(
                                        "GetUser",
                                        GetUserInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one user by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnUserRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetUser";
    }

    @Override
    public StepList<GetUserInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the user record."
    public static final class ReturnUserRecord implements Step<GetUserResult> {
        @Override
        public Class<GetUserResult> getInputType() {
            return GetUserResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetUserResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
