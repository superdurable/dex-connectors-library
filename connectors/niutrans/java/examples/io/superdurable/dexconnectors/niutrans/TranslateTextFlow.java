// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.niutrans;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.niutrans.TranslateTextFlow.TranslateTextRequest;
import io.superdurable.dexconnectors.niutrans.TranslationSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Translate source text between two languages. */
public final class TranslateTextFlow implements Flow<TranslateTextRequest> {
    /** Form input for this NiuTrans Flow. */
    public static final class TranslateTextRequest {
        /** Source text, up to 1000 Unicode code points. */
        public String text;

        /** Provider source language code. */
        public String from;

        /** Provider target language code. */
        public String to;

        /** Construct a selection for Dex Web. */
        public TranslateTextRequest() {}

        /** Select text and its source and target languages. */
        public TranslateTextRequest(String text, String from, String to) {
            this.text = text;
            this.from = from;
            this.to = to;
        }
    }

    private final QueryStep<
                    TranslateTextRequest,
                    TranslateTextInput,
                    TranslateTextOutput,
                    TranslateTextResult>
            query;
    private final ReturnTranslateTextOutput complete = new ReturnTranslateTextOutput();

    /** Bind the NiuTrans query when the Worker registers this Flow. */
    public TranslateTextFlow(Query<TranslateTextInput, TranslateTextOutput> operation) {
        query =
                new QueryStep<
                        TranslateTextRequest,
                        TranslateTextInput,
                        TranslateTextOutput,
                        TranslateTextResult>(
                        TranslationSteps.newTranslateTextStep(
                                        "TranslateText",
                                        TranslateTextRequest.class,
                                        new StepAnnotations(
                                                "niutrans",
                                                "NiuTrans",
                                                "Translate the source text into the selected target language."),
                                        operation,
                                        new ConnectionRef("niutrans", "niutrans"),
                                        input ->
                                                new TranslateTextInput(
                                                        input.text, input.from, input.to))
                                .branch("translated", ReturnTranslateTextOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNiuTransTranslateText";
    }

    @Override
    public StepList<TranslateTextRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:niutrans group-label:"NiuTrans"
    // dex:explanation text:"Return the NiuTrans result."
    public static final class ReturnTranslateTextOutput implements Step<TranslateTextResult> {
        @Override
        public Class<TranslateTextResult> getInputType() {
            return TranslateTextResult.class;
        }

        @Override
        public StepDecision execute(Context context, TranslateTextResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
