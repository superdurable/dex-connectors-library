// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gugudata;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gugudata.SegmentTextFlow.TextSegmentationRequest;
import io.superdurable.dexconnectors.gugudata.TextSegmentationSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Segment Chinese text into comma-separated words. */
public final class SegmentTextFlow implements Flow<TextSegmentationRequest> {
    /** Form input for this GuGuData Flow. */
    public static final class TextSegmentationRequest {
        /** Nonblank text of at most 2000 UTF-16 code units. */
        public String text;

        /** Create a request for Dex Web. */
        public TextSegmentationRequest() {}

        /** Select the text to segment. */
        public TextSegmentationRequest(String text) {
            this.text = text;
        }
    }

    private final QueryStep<
                    TextSegmentationRequest, SegmentTextInput, SegmentTextOutput, SegmentTextResult>
            query;
    private final ReturnSegmentTextOutput complete = new ReturnSegmentTextOutput();

    /** Bind the GuGuData query when the Worker registers this Flow. */
    public SegmentTextFlow(Query<SegmentTextInput, SegmentTextOutput> operation) {
        query =
                new QueryStep<
                        TextSegmentationRequest,
                        SegmentTextInput,
                        SegmentTextOutput,
                        SegmentTextResult>(
                        TextSegmentationSteps.newSegmentTextStep(
                                        "SegmentText",
                                        TextSegmentationRequest.class,
                                        new StepAnnotations(
                                                "segment-text",
                                                "GuGuData text segmentation",
                                                "Segment Chinese text into comma-separated words."),
                                        operation,
                                        new ConnectionRef("gugudata", "gugudata"),
                                        input -> new SegmentTextInput(input.text))
                                .branch("segmented", ReturnSegmentTextOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGuGuDataSegmentText";
    }

    @Override
    public StepList<TextSegmentationRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:segment-text group-label:"GuGuData text segmentation"
    // dex:explanation text:"Return the GuGuData result."
    public static final class ReturnSegmentTextOutput implements Step<SegmentTextResult> {
        @Override
        public Class<SegmentTextResult> getInputType() {
            return SegmentTextResult.class;
        }

        @Override
        public StepDecision execute(Context context, SegmentTextResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
