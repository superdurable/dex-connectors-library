// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youdao;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.youdao.TranslateTextFlow.TranslateTextRequest;
import io.superdurable.dexconnectors.youdao.TranslationSteps.*;

/** Translate source text between two languages. */
public final class TranslateTextFlow implements Flow<TranslateTextRequest> {
    /** Form input for this Youdao Flow. */
    public static final class TranslateTextRequest {
        /** Source text, up to 5000 Unicode code points. */
        public String text;

        /** Provider source language code. */
        public String sourceLanguage;

        /** Provider target language code. */
        public String targetLanguage;

        /** Construct a selection for Dex Web. */
        public TranslateTextRequest() {}

        /** Select text and its source and target languages. */
        public TranslateTextRequest(String text, String sourceLanguage, String targetLanguage) {
            this.text = text;
            this.sourceLanguage = sourceLanguage;
            this.targetLanguage = targetLanguage;
        }
    }

    private final QueryStep<
                    TranslateTextRequest, TranslateTextInput, TextTranslation, TranslateTextResult>
            query;
    private final ReturnTextTranslation complete = new ReturnTextTranslation();

    /** Bind the Youdao query when the Worker registers this Flow. */
    public TranslateTextFlow(Query<TranslateTextInput, TextTranslation> operation) {
        query =
                new QueryStep<
                        TranslateTextRequest,
                        TranslateTextInput,
                        TextTranslation,
                        TranslateTextResult>(
                        TranslationSteps.newTranslateTextStep(
                                        "TranslateText",
                                        TranslateTextRequest.class,
                                        new StepAnnotations(
                                                "youdao",
                                                "Youdao",
                                                "Translate the source text into the selected target language."),
                                        operation,
                                        new ConnectionRef("youdao", "youdao"),
                                        input ->
                                                new TranslateTextInput(
                                                        input.text,
                                                        input.sourceLanguage,
                                                        input.targetLanguage))
                                .branch("translated", ReturnTextTranslation.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaYoudaoTranslateText";
    }

    @Override
    public StepList<TranslateTextRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:youdao group-label:"Youdao"
    // dex:explanation text:"Return the Youdao result."
    public static final class ReturnTextTranslation implements Step<TranslateTextResult> {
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
