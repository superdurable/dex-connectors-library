// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one client by Harvest ID. */
public final class GetClientFlow implements Flow<GetClientInput> {
    private final QueryStep<GetClientInput, GetClientInput, ClientRecord, GetClientResult> query;
    private final ReturnClientRecord complete = new ReturnClientRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetClientFlow(Query<GetClientInput, ClientRecord> operation) {
        query =
                new QueryStep<GetClientInput, GetClientInput, ClientRecord, GetClientResult>(
                        HarvestSteps.newGetClientStep(
                                        "GetClient",
                                        GetClientInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one client by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnClientRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetClient";
    }

    @Override
    public StepList<GetClientInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the client record."
    public static final class ReturnClientRecord implements Step<GetClientResult> {
        @Override
        public Class<GetClientResult> getInputType() {
            return GetClientResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetClientResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
