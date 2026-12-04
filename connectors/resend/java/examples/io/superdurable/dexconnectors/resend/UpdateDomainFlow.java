// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.DomainReference;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update domain in Resend. */
public final class UpdateDomainFlow implements Flow<UpdateDomainInput> {
    private final MutationStep<
                    UpdateDomainInput, UpdateDomainInput, DomainReference, UpdateDomainResult>
            action;
    private final ReturnDomainReference complete = new ReturnDomainReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateDomainFlow(Mutation<UpdateDomainInput, DomainReference> operation) {
        action =
                new MutationStep<
                        UpdateDomainInput, UpdateDomainInput, DomainReference, UpdateDomainResult>(
                        ResourceUpdateSteps.newUpdateDomainStep(
                                        "UpdateDomain",
                                        UpdateDomainInput.class,
                                        new StepAnnotations(
                                                "update-domain",
                                                "Resend",
                                                "Update domain in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnDomainReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateDomain";
    }

    @Override
    public StepList<UpdateDomainInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-domain group-label:"Resend"
    // dex:explanation text:"Return the DomainReference result."
    public static final class ReturnDomainReference implements Step<UpdateDomainResult> {
        @Override
        public Class<UpdateDomainResult> getInputType() {
            return UpdateDomainResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateDomainResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
