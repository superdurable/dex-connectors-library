// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.heap.HeapSteps.*;
import io.superdurable.dexconnectors.heap.SetUserPropertiesFlow.UserSelection;
import io.superdurable.dexconnectors.sdk.*;

/** Run the setUserProperties mutation on the named Heap environment. */
public final class SetUserPropertiesFlow implements Flow<UserSelection> {
    /** Form input for this Heap Flow. */
    public static final class UserSelection {
        /** Stable Heap user identity. */
        public String identity;

        /** Selected non-secret string properties. */
        public java.util.Map<String, String> properties;

        /** Create an empty input for Dex Web. */
        public UserSelection() {}

        /** Select values for the Heap write. */
        public UserSelection(String identity, java.util.Map<String, String> properties) {
            this.identity = identity;
            this.properties = properties;
        }
    }

    private final MutationStep<
                    UserSelection,
                    SetUserPropertiesInput,
                    UserPropertiesResult,
                    SetUserPropertiesResult>
            update;
    private final ReturnUserPropertiesResult complete = new ReturnUserPropertiesResult();

    /** Bind the Heap mutation when the Worker registers this Flow. */
    public SetUserPropertiesFlow(Mutation<SetUserPropertiesInput, UserPropertiesResult> operation) {
        update =
                new MutationStep<
                        UserSelection,
                        SetUserPropertiesInput,
                        UserPropertiesResult,
                        SetUserPropertiesResult>(
                        HeapSteps.newSetUserPropertiesStep(
                                        "SetUserProperties",
                                        UserSelection.class,
                                        new StepAnnotations(
                                                "heap",
                                                "Heap",
                                                "Submit the setUserProperties request."),
                                        operation,
                                        new ConnectionRef("heap", "heap"),
                                        input ->
                                                new SetUserPropertiesInput(
                                                        input.identity, input.properties))
                                .branch("accepted", ReturnUserPropertiesResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHeapSetUserProperties";
    }

    @Override
    public StepList<UserSelection> getSteps() {
        return StepList.startStep(update).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:heap group-label:"Heap"
    // dex:explanation text:"Return the Heap result."
    public static final class ReturnUserPropertiesResult implements Step<SetUserPropertiesResult> {
        @Override
        public Class<SetUserPropertiesResult> getInputType() {
            return SetUserPropertiesResult.class;
        }

        @Override
        public StepDecision execute(Context context, SetUserPropertiesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
