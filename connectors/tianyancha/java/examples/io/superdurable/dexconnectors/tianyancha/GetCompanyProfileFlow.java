// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianyancha;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tianyancha.CompanyProfileSteps.*;
import io.superdurable.dexconnectors.tianyancha.GetCompanyProfileFlow.CompanyProfileRequest;

/** Read selected business registration facts for one company. */
public final class GetCompanyProfileFlow implements Flow<CompanyProfileRequest> {
    /** Form input for this Tianyancha Flow. */
    public static final class CompanyProfileRequest {
        /** Company name, registration number, credit code, or provider identifier. */
        public String keyword;

        /** Create a request for Dex Web. */
        public CompanyProfileRequest() {}

        /** Select the company profile to read. */
        public CompanyProfileRequest(String keyword) {
            this.keyword = keyword;
        }
    }

    private final QueryStep<
                    CompanyProfileRequest,
                    GetCompanyProfileInput,
                    GetCompanyProfileOutput,
                    GetCompanyProfileResult>
            query;
    private final ReturnGetCompanyProfileOutput complete = new ReturnGetCompanyProfileOutput();

    /** Bind the Tianyancha query when the Worker registers this Flow. */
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
                                                "Tianyancha company profile",
                                                "Read selected business registration facts for one"
                                                        + " company."),
                                        operation,
                                        new ConnectionRef("tianyancha", "tianyancha"),
                                        input -> new GetCompanyProfileInput(input.keyword))
                                .branch("found", ReturnGetCompanyProfileOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTianyanchaGetCompanyProfile";
    }

    @Override
    public StepList<CompanyProfileRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:companies group-label:"Tianyancha company profile"
    // dex:explanation text:"Return the Tianyancha result."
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
