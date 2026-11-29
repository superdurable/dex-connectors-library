// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.submail.SubmailSteps.*;

/** Read the SMS credit balances. */
public final class GetSMSBalanceFlow implements Flow<GetSMSBalanceInput> {
    private final QueryStep<GetSMSBalanceInput, GetSMSBalanceInput, SMSBalance, GetSMSBalanceResult>
            query;
    private final ReturnBalance complete = new ReturnBalance();

    /** Bind the Submail query when the Worker registers this Flow. */
    public GetSMSBalanceFlow(Query<GetSMSBalanceInput, SMSBalance> operation) {
        query =
                new QueryStep<
                        GetSMSBalanceInput, GetSMSBalanceInput, SMSBalance, GetSMSBalanceResult>(
                        SubmailSteps.newGetSMSBalanceStep(
                                        "GetSMSBalance",
                                        GetSMSBalanceInput.class,
                                        new StepAnnotations(
                                                "balance",
                                                "Balance",
                                                "Read the SMS credit balances."),
                                        operation,
                                        new ConnectionRef("submail", "submail"),
                                        input -> input)
                                .branch("found", ReturnBalance.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSubmailGetSMSBalance";
    }

    @Override
    public StepList<GetSMSBalanceInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:balance group-label:"Balance"
    // dex:explanation text:"Return the SMS credit balances."
    public static final class ReturnBalance implements Step<GetSMSBalanceResult> {
        @Override
        public Class<GetSMSBalanceResult> getInputType() {
            return GetSMSBalanceResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSMSBalanceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
