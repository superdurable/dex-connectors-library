// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the current user. */
public final class GetCurrentUserFlow implements Flow<GetCurrentUserInput> {
    private final QueryStep<
                    GetCurrentUserInput, GetCurrentUserInput, UserRecord, GetCurrentUserResult>
            query;
    private final ReturnUserRecord complete = new ReturnUserRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetCurrentUserFlow(Query<GetCurrentUserInput, UserRecord> operation) {
        query =
                new QueryStep<
                        GetCurrentUserInput, GetCurrentUserInput, UserRecord, GetCurrentUserResult>(
                        HarvestSteps.newGetCurrentUserStep(
                                        "GetCurrentUser",
                                        GetCurrentUserInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Read the current user."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnUserRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetCurrentUser";
    }

    @Override
    public StepList<GetCurrentUserInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the current user record."
    public static final class ReturnUserRecord implements Step<GetCurrentUserResult> {
        @Override
        public Class<GetCurrentUserResult> getInputType() {
            return GetCurrentUserResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCurrentUserResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
