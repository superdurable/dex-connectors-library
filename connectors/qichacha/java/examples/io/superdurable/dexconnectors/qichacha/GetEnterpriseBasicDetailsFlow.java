// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.qichacha.EnterpriseDetailsSteps.*;
import io.superdurable.dexconnectors.qichacha.GetEnterpriseBasicDetailsFlow.EnterpriseDetailsRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read mainland enterprise registration details. */
public final class GetEnterpriseBasicDetailsFlow implements Flow<EnterpriseDetailsRequest> {
    /** Form input for this Qichacha Flow. */
    public static final class EnterpriseDetailsRequest {
        /** Read mainland enterprise registration details. */
        public String keyword;

        /** Create a request for Dex Web. */
        public EnterpriseDetailsRequest() {}

        /** Select the registration details to read. */
        public EnterpriseDetailsRequest(String keyword) {
            this.keyword = keyword;
        }
    }

    private final QueryStep<
                    EnterpriseDetailsRequest,
                    GetEnterpriseBasicDetailsInput,
                    GetEnterpriseBasicDetailsOutput,
                    GetEnterpriseBasicDetailsResult>
            query;
    private final ReturnGetEnterpriseBasicDetailsOutput complete =
            new ReturnGetEnterpriseBasicDetailsOutput();

    /** Bind the Qichacha query when the Worker registers this Flow. */
    public GetEnterpriseBasicDetailsFlow(
            Query<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOutput> operation) {
        query =
                new QueryStep<
                        EnterpriseDetailsRequest,
                        GetEnterpriseBasicDetailsInput,
                        GetEnterpriseBasicDetailsOutput,
                        GetEnterpriseBasicDetailsResult>(
                        EnterpriseDetailsSteps.newGetEnterpriseBasicDetailsStep(
                                        "GetEnterpriseBasicDetails",
                                        EnterpriseDetailsRequest.class,
                                        new StepAnnotations(
                                                "registration",
                                                "Qichacha registration details",
                                                "Read mainland enterprise registration details."),
                                        operation,
                                        new ConnectionRef("qichacha", "qichacha"),
                                        input -> new GetEnterpriseBasicDetailsInput(input.keyword))
                                .branch("fetched", ReturnGetEnterpriseBasicDetailsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaQichachaGetEnterpriseBasicDetails";
    }

    @Override
    public StepList<EnterpriseDetailsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:registration group-label:"Qichacha registration details"
    // dex:explanation text:"Return the Qichacha result."
    public static final class ReturnGetEnterpriseBasicDetailsOutput
            implements Step<GetEnterpriseBasicDetailsResult> {
        @Override
        public Class<GetEnterpriseBasicDetailsResult> getInputType() {
            return GetEnterpriseBasicDetailsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetEnterpriseBasicDetailsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
