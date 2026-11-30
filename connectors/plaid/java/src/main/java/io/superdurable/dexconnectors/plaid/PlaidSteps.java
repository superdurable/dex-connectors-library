// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Plaid. */
public final class PlaidSteps {
    private PlaidSteps() {}

    /** Concrete Dex Step input for a GetAccounts result. */
    public static final class GetAccountsResult extends QueryResult<AccountsSnapshot> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public GetAccountsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AccountsSnapshot value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetAccounts query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound Plaid operation.
     * @param connection Reference to the project’s Plaid connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, GetAccountsInput, AccountsSnapshot, GetAccountsResult>
                    newGetAccountsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAccountsInput, AccountsSnapshot> operation,
                            ConnectionRef connection,
                            Function<I, GetAccountsInput> mapInput) {
        if (!"plaid".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Plaid connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAccountsResult::new);
    }

    /** Concrete Dex Step input for a GetItem result. */
    public static final class GetItemResult extends QueryResult<ItemSummary> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public GetItemResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ItemSummary value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetItem query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound Plaid operation.
     * @param connection Reference to the project’s Plaid connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, GetItemInput, ItemSummary, GetItemResult> newGetItemStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetItemInput, ItemSummary> operation,
                    ConnectionRef connection,
                    Function<I, GetItemInput> mapInput) {
        if (!"plaid".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Plaid connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetItemResult::new);
    }

    /** Concrete Dex Step input for a RemoveItem result. */
    public static final class RemoveItemResult extends MutationResult<ItemRemoval> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public RemoveItemResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ItemRemoval value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the RemoveItem mutation to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound Plaid operation.
     * @param connection Reference to the project’s Plaid connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            MutationStep.ConfigBuilder<I, RemoveItemInput, ItemRemoval, RemoveItemResult>
                    newRemoveItemStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<RemoveItemInput, ItemRemoval> operation,
                            ConnectionRef connection,
                            Function<I, RemoveItemInput> mapInput) {
        if (!"plaid".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Plaid connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                RemoveItemResult::new);
    }
}
