// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.plaid.PlaidSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the account IDs, types and subtypes for the linked Item. */
public final class GetAccountsFlow implements Flow<GetAccountsInput> {
    private final QueryStep<GetAccountsInput, GetAccountsInput, AccountsSnapshot, GetAccountsResult>
            query;
    private final ReturnAccountsSnapshot complete = new ReturnAccountsSnapshot();

    /** Bind the Plaid query when the Worker registers this Flow. */
    public GetAccountsFlow(Query<GetAccountsInput, AccountsSnapshot> operation) {
        query =
                new QueryStep<
                        GetAccountsInput, GetAccountsInput, AccountsSnapshot, GetAccountsResult>(
                        PlaidSteps.newGetAccountsStep(
                                        "GetAccounts",
                                        GetAccountsInput.class,
                                        new StepAnnotations(
                                                "plaid",
                                                "Plaid",
                                                "Read the account IDs, types and subtypes for the"
                                                        + " linked Item."),
                                        operation,
                                        new ConnectionRef("plaid", "plaid"),
                                        input -> input)
                                .branch("found", ReturnAccountsSnapshot.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPlaidGetAccounts";
    }

    @Override
    public StepList<GetAccountsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:plaid group-label:"Plaid"
    // dex:explanation text:"Return the selected Plaid result."
    public static final class ReturnAccountsSnapshot implements Step<GetAccountsResult> {
        @Override
        public Class<GetAccountsResult> getInputType() {
            return GetAccountsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAccountsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
