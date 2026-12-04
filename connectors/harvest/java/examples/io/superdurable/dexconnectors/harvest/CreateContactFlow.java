// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest contact. */
public final class CreateContactFlow implements Flow<CreateContactInput> {
    private final MutationStep<
                    CreateContactInput, CreateContactInput, ContactRecord, CreateContactResult>
            creation;
    private final ReturnCreateContactRecord complete = new ReturnCreateContactRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateContactFlow(Mutation<CreateContactInput, ContactRecord> operation) {
        creation =
                new MutationStep<
                        CreateContactInput, CreateContactInput, ContactRecord, CreateContactResult>(
                        HarvestSteps.newCreateContactStep(
                                        "CreateContact",
                                        CreateContactInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest contact."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateContactRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateContact";
    }

    @Override
    public StepList<CreateContactInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateContactRecord implements Step<CreateContactResult> {
        @Override
        public Class<CreateContactResult> getInputType() {
            return CreateContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
