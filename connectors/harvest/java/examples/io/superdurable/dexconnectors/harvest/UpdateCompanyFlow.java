// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update the selected Harvest company. */
public final class UpdateCompanyFlow implements Flow<UpdateCompanyInput> {
    private final MutationStep<
                    UpdateCompanyInput, UpdateCompanyInput, CompanyRecord, UpdateCompanyResult>
            update;
    private final ReturnUpdateCompanyRecord complete = new ReturnUpdateCompanyRecord();

    /** Bind the Harvest update when the Worker registers this Flow. */
    public UpdateCompanyFlow(Mutation<UpdateCompanyInput, CompanyRecord> operation) {
        update =
                new MutationStep<
                        UpdateCompanyInput, UpdateCompanyInput, CompanyRecord, UpdateCompanyResult>(
                        HarvestSteps.newUpdateCompanyStep(
                                        "UpdateCompany",
                                        UpdateCompanyInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Update the selected Harvest company."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("updated", ReturnUpdateCompanyRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestUpdateCompany";
    }

    @Override
    public StepList<UpdateCompanyInput> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the updated record."
    public static final class ReturnUpdateCompanyRecord implements Step<UpdateCompanyResult> {
        @Override
        public Class<UpdateCompanyResult> getInputType() {
            return UpdateCompanyResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateCompanyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
