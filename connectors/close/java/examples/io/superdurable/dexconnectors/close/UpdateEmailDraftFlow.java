// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close email draft fields. */
public final class UpdateEmailDraftFlow implements Flow<UpdateEmailDraftInput> {
    private final MutationStep<
                    UpdateEmailDraftInput,
                    UpdateEmailDraftInput,
                    EmailActivity,
                    UpdateEmailDraftResult>
            replacement;
    private final ReturnEmailActivity complete = new ReturnEmailActivity();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateEmailDraftFlow(Mutation<UpdateEmailDraftInput, EmailActivity> operation) {
        replacement =
                new MutationStep<
                        UpdateEmailDraftInput,
                        UpdateEmailDraftInput,
                        EmailActivity,
                        UpdateEmailDraftResult>(
                        CloseSteps.newUpdateEmailDraftStep(
                                        "UpdateEmailDraft",
                                        UpdateEmailDraftInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close email draft fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnEmailActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateEmailDraft";
    }

    @Override
    public StepList<UpdateEmailDraftInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnEmailActivity implements Step<UpdateEmailDraftResult> {
        @Override
        public Class<UpdateEmailDraftResult> getInputType() {
            return UpdateEmailDraftResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateEmailDraftResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
