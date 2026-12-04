// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yuandian;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.yuandian.CompanyProfileSteps.*;
import io.superdurable.dexconnectors.yuandian.GetCompanyProfileFlow.CompanyProfileRequest;

/** Read selected business registration facts for one company. */
public final class GetCompanyProfileFlow implements Flow<CompanyProfileRequest> {
    /** Form input for this Yuandian Flow. */
    public static final class CompanyProfileRequest {
        /** 18-character uppercase unified social credit code. */
        public String creditCode;

        /** Create a request for Dex Web. */
        public CompanyProfileRequest() {}

        /** Select the company profile to read. */
        public CompanyProfileRequest(String creditCode) {
            this.creditCode = creditCode;
        }
    }

    private final QueryStep<
                    CompanyProfileRequest,
                    GetCompanyProfileInput,
                    GetCompanyProfileOutput,
                    GetCompanyProfileResult>
            query;
    private final ReturnGetCompanyProfileOutput complete = new ReturnGetCompanyProfileOutput();

    /** Bind the Yuandian query when the Worker registers this Flow. */
    public GetCompanyProfileFlow(Query<GetCompanyProfileInput, GetCompanyProfileOutput> operation) {
        query =
                new QueryStep<
                        CompanyProfileRequest,
                        GetCompanyProfileInput,
                        GetCompanyProfileOutput,
                        GetCompanyProfileResult>(
                        CompanyProfileSteps.newGetCompanyProfileStep(
                                        "GetCompanyProfile",
                                        CompanyProfileRequest.class,
                                        new StepAnnotations(
                                                "companies",
                                                "Yuandian company profile",
                                                "Read selected business registration facts for one"
                                                    + " company."),
                                        operation,
                                        new ConnectionRef("yuandian", "yuandian"),
                                        input -> new GetCompanyProfileInput(input.creditCode))
                                .branch("found", ReturnGetCompanyProfileOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaYuandianGetCompanyProfile";
    }

    @Override
    public StepList<CompanyProfileRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:companies group-label:"Yuandian company profile"
    // dex:explanation text:"Return the Yuandian result."
    public static final class ReturnGetCompanyProfileOutput
            implements Step<GetCompanyProfileResult> {
        @Override
        public Class<GetCompanyProfileResult> getInputType() {
            return GetCompanyProfileResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCompanyProfileResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
