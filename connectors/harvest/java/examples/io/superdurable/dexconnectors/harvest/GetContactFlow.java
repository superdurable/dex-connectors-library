// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one contact by Harvest ID. */
public final class GetContactFlow implements Flow<GetContactInput> {
    private final QueryStep<GetContactInput, GetContactInput, ContactRecord, GetContactResult>
            query;
    private final ReturnContactRecord complete = new ReturnContactRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetContactFlow(Query<GetContactInput, ContactRecord> operation) {
        query =
                new QueryStep<GetContactInput, GetContactInput, ContactRecord, GetContactResult>(
                        HarvestSteps.newGetContactStep(
                                        "GetContact",
                                        GetContactInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one contact by Harvest ID."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnContactRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetContact";
    }

    @Override
    public StepList<GetContactInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the contact record."
    public static final class ReturnContactRecord implements Step<GetContactResult> {
        @Override
        public Class<GetContactResult> getInputType() {
            return GetContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
