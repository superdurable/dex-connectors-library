// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.*;
import io.superdurable.dexconnectors.resend.ResourceActionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Publish template from Resend. */
public final class PublishTemplateFlow implements Flow<PublishTemplateInput> {
    private final MutationStep<
                    PublishTemplateInput,
                    PublishTemplateInput,
                    TemplateReference,
                    PublishTemplateResult>
            action;
    private final ReturnTemplateReference complete = new ReturnTemplateReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public PublishTemplateFlow(Mutation<PublishTemplateInput, TemplateReference> operation) {
        action =
                new MutationStep<
                        PublishTemplateInput,
                        PublishTemplateInput,
                        TemplateReference,
                        PublishTemplateResult>(
                        ResourceActionSteps.newPublishTemplateStep(
                                        "PublishTemplate",
                                        PublishTemplateInput.class,
                                        new StepAnnotations(
                                                "publish-template",
                                                "Resend",
                                                "Publish template from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("published", ReturnTemplateReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendPublishTemplate";
    }

    @Override
    public StepList<PublishTemplateInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:publish-template group-label:"Resend"
    // dex:explanation text:"Return the TemplateReference result."
    public static final class ReturnTemplateReference implements Step<PublishTemplateResult> {
        @Override
        public Class<PublishTemplateResult> getInputType() {
            return PublishTemplateResult.class;
        }

        @Override
        public StepDecision execute(Context context, PublishTemplateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
