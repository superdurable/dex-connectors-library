// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the connected company. */
public final class GetCompanyFlow implements Flow<GetCompanyInput> {
    private final QueryStep<GetCompanyInput, GetCompanyInput, CompanyRecord, GetCompanyResult>
            query;
    private final ReturnCompanyRecord complete = new ReturnCompanyRecord();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public GetCompanyFlow(Query<GetCompanyInput, CompanyRecord> operation) {
        query =
                new QueryStep<GetCompanyInput, GetCompanyInput, CompanyRecord, GetCompanyResult>(
                        HarvestSteps.newGetCompanyStep(
                                        "GetCompany",
                                        GetCompanyInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read the connected company."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("found", ReturnCompanyRecord.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestGetCompany";
    }

    @Override
    public StepList<GetCompanyInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the company record."
    public static final class ReturnCompanyRecord implements Step<GetCompanyResult> {
        @Override
        public Class<GetCompanyResult> getInputType() {
            return GetCompanyResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCompanyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
