// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.esign;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.esign.ESignSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the signing status. */
public final class GetSignFlowStatusFlow implements Flow<GetSignFlowStatusInput> {
    private final QueryStep<
                    GetSignFlowStatusInput,
                    GetSignFlowStatusInput,
                    GetSignFlowStatusOutput,
                    GetSignFlowStatusResult>
            query;
    private final ReturnStatus complete = new ReturnStatus();

    /** Bind the ESign query when the Worker registers this Flow. */
    public GetSignFlowStatusFlow(Query<GetSignFlowStatusInput, GetSignFlowStatusOutput> operation) {
        query =
                new QueryStep<
                        GetSignFlowStatusInput,
                        GetSignFlowStatusInput,
                        GetSignFlowStatusOutput,
                        GetSignFlowStatusResult>(
                        ESignSteps.newGetSignFlowStatusStep(
                                        "GetSignFlowStatus",
                                        GetSignFlowStatusInput.class,
                                        new StepAnnotations(
                                                "signing", "Signing", "Read the signing status."),
                                        operation,
                                        new ConnectionRef("esign", "esign"),
                                        input -> input)
                                .branch("found", ReturnStatus.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaESignGetSignFlowStatus";
    }

    @Override
    public StepList<GetSignFlowStatusInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:signing group-label:"Signing"
    // dex:explanation text:"Return the signing status."
    public static final class ReturnStatus implements Step<GetSignFlowStatusResult> {
        @Override
        public Class<GetSignFlowStatusResult> getInputType() {
            return GetSignFlowStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSignFlowStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
