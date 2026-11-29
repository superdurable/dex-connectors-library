// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest client. */
public final class CreateClientFlow implements Flow<CreateClientInput> {
    private final MutationStep<
                    CreateClientInput, CreateClientInput, ClientRecord, CreateClientResult>
            creation;
    private final ReturnCreateClientRecord complete = new ReturnCreateClientRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateClientFlow(Mutation<CreateClientInput, ClientRecord> operation) {
        creation =
                new MutationStep<
                        CreateClientInput, CreateClientInput, ClientRecord, CreateClientResult>(
                        HarvestSteps.newCreateClientStep(
                                        "CreateClient",
                                        CreateClientInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest client."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateClientRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateClient";
    }

    @Override
    public StepList<CreateClientInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateClientRecord implements Step<CreateClientResult> {
        @Override
        public Class<CreateClientResult> getInputType() {
            return CreateClientResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateClientResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
