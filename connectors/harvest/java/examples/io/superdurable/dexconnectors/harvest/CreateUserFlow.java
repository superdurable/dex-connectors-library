// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Harvest user. */
public final class CreateUserFlow implements Flow<CreateUserInput> {
    private final MutationStep<CreateUserInput, CreateUserInput, UserRecord, CreateUserResult>
            creation;
    private final ReturnCreateUserRecord complete = new ReturnCreateUserRecord();

    /** Bind the Harvest creation when the Worker registers this Flow. */
    public CreateUserFlow(Mutation<CreateUserInput, UserRecord> operation) {
        creation =
                new MutationStep<CreateUserInput, CreateUserInput, UserRecord, CreateUserResult>(
                        HarvestSteps.newCreateUserStep(
                                        "CreateUser",
                                        CreateUserInput.class,
                                        new StepAnnotations(
                                                "records", "Records", "Create a Harvest user."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("created", ReturnCreateUserRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestCreateUser";
    }

    @Override
    public StepList<CreateUserInput> getSteps() {
        return StepList.startStep(creation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the created record."
    public static final class ReturnCreateUserRecord implements Step<CreateUserResult> {
        @Override
        public Class<CreateUserResult> getInputType() {
            return CreateUserResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateUserResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
