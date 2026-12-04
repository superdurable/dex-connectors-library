// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.heap.HeapSteps.*;
import io.superdurable.dexconnectors.heap.SetAccountPropertiesFlow.AccountSelection;
import io.superdurable.dexconnectors.sdk.*;

/** Run the setAccountProperties mutation on the named Heap environment. */
public final class SetAccountPropertiesFlow implements Flow<AccountSelection> {
    /** Form input for this Heap Flow. */
    public static final class AccountSelection {
        /** Stable Heap account identity. */
        public String accountId;

        /** Selected non-secret string properties. */
        public java.util.Map<String, String> properties;

        /** Create an empty input for Dex Web. */
        public AccountSelection() {}

        /** Select values for the Heap write. */
        public AccountSelection(String accountId, java.util.Map<String, String> properties) {
            this.accountId = accountId;
            this.properties = properties;
        }
    }

    private final MutationStep<
                    AccountSelection,
                    SetAccountPropertiesInput,
                    AccountPropertiesResult,
                    SetAccountPropertiesResult>
            update;
    private final ReturnAccountPropertiesResult complete = new ReturnAccountPropertiesResult();

    /** Bind the Heap mutation when the Worker registers this Flow. */
    public SetAccountPropertiesFlow(
            Mutation<SetAccountPropertiesInput, AccountPropertiesResult> operation) {
        update =
                new MutationStep<
                        AccountSelection,
                        SetAccountPropertiesInput,
                        AccountPropertiesResult,
                        SetAccountPropertiesResult>(
                        HeapSteps.newSetAccountPropertiesStep(
                                        "SetAccountProperties",
                                        AccountSelection.class,
                                        new StepAnnotations(
                                                "heap",
                                                "Heap",
                                                "Submit the setAccountProperties request."),
                                        operation,
                                        new ConnectionRef("heap", "heap"),
                                        input ->
                                                new SetAccountPropertiesInput(
                                                        input.accountId, input.properties))
                                .branch("accepted", ReturnAccountPropertiesResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHeapSetAccountProperties";
    }

    @Override
    public StepList<AccountSelection> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:heap group-label:"Heap"
    // dex:explanation text:"Return the Heap result."
    public static final class ReturnAccountPropertiesResult
            implements Step<SetAccountPropertiesResult> {
        @Override
        public Class<SetAccountPropertiesResult> getInputType() {
            return SetAccountPropertiesResult.class;
        }

        @Override
        public StepDecision execute(Context context, SetAccountPropertiesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
