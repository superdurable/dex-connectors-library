// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Enroll or invite one person into an account. */
public final class EnrollPersonFlow implements Flow<EnrollPersonInput> {
    private final MutationStep<
                    EnrollPersonInput, EnrollPersonInput, EnrollmentResult, EnrollmentResultBranch>
            action;
    private final ReturnEnrollmentResult complete = new ReturnEnrollmentResult();

    /** Bind the Basecamp action when the Worker registers this Flow. */
    public EnrollPersonFlow(Mutation<EnrollPersonInput, EnrollmentResult> operation) {
        action =
                new MutationStep<
                        EnrollPersonInput,
                        EnrollPersonInput,
                        EnrollmentResult,
                        EnrollmentResultBranch>(
                        ResourceSteps.newEnrollPersonStep(
                                        "EnrollPerson",
                                        EnrollPersonInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Enroll or invite one person into an account."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("enrolled", ReturnEnrollmentResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampEnrollPerson";
    }

    @Override
    public StepList<EnrollPersonInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the acknowledged change to the caller."
    public static final class ReturnEnrollmentResult implements Step<EnrollmentResultBranch> {
        @Override
        public Class<EnrollmentResultBranch> getInputType() {
            return EnrollmentResultBranch.class;
        }

        @Override
        public StepDecision execute(Context context, EnrollmentResultBranch result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
