// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Read page properties and one bounded rendering of its content. */
public final class GetPageFlow implements Flow<GetPageFlow.Request> {
    private final Query<GetPageInput, GetPageOutput> operation;

    /** Bind the Notion page read when registering this Flow. */
    public GetPageFlow(Query<GetPageInput, GetPageOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaNotionGetPage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadPageStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Page selection and optional content bounds. */
    public static final class Request {
        /** Dashed or compact page ID, or a Notion link. */
        public String pageId;
        /** Read page metadata alone when true. */
        public Boolean skipContent;
        /** Maximum number of top-level blocks. */
        public Long maxBlocks;
        /** Maximum number of Unicode characters in the rendered text. */
        public Long maxTextCharacters;
    }

    // dex:group group-id:notion group-label:"Notion"
    // dex:explanation text:"Read a Notion page and render its top-level blocks within the requested bounds."
    public static final class ReadPageStep implements Step<Request> {
        private final Query<GetPageInput, GetPageOutput> operation;

        ReadPageStep(Query<GetPageInput, GetPageOutput> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return NotionExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            GetPageInput request = new GetPageInput(input.pageId, Boolean.TRUE.equals(input.skipContent),
                    input.maxBlocks == null ? 0 : input.maxBlocks,
                    input.maxTextCharacters == null ? 0 : input.maxTextCharacters);
            QueryResult<GetPageOutput> result = NotionExampleOperations.read(context, operation, request);
            if (!"found".equals(result.getBranch()))
                return StepDecision.forceFail("Notion page read selected " + result.getBranch());
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
