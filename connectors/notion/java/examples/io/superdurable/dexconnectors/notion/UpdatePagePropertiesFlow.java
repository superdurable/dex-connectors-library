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
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import java.util.Collections;

/** Set an absolute title on a page shared with the Notion connection. */
public final class UpdatePagePropertiesFlow implements Flow<UpdatePagePropertiesFlow.Request> {
    private final Mutation<UpdatePagePropertiesInput, UpdatePagePropertiesOutput> operation;

    /** Bind the Notion Mutation when registering this Flow. */
    public UpdatePagePropertiesFlow(Mutation<UpdatePagePropertiesInput, UpdatePagePropertiesOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaNotionUpdatePageProperties";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new UpdatePageTitleStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Page ID and new title. */
    public static final class Request {
        /** Page ID or Notion page link. */
        public String pageId;
        /** Replacement title. An empty title clears the property. */
        public String title;
        /** Optional title column name. Blank uses Notion's stable title property ID. */
        public String titleProperty;
    }

    // dex:group group-id:notion group-label:"Notion"
    // dex:explanation text:"Set an absolute Notion page title so retries send the same update."
    public static final class UpdatePageTitleStep implements Step<Request> {
        private final Mutation<UpdatePagePropertiesInput, UpdatePagePropertiesOutput> operation;

        UpdatePageTitleStep(Mutation<UpdatePagePropertiesInput, UpdatePagePropertiesOutput> operation) {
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
            String property = input.titleProperty == null || input.titleProperty.isEmpty()
                    ? PropertyValue.TITLE_PROPERTY_ID : input.titleProperty;
            UpdatePagePropertiesInput request = new UpdatePagePropertiesInput(input.pageId,
                    Collections.singletonMap(property, PropertyValue.title(input.title)));
            MutationResult<UpdatePagePropertiesOutput> result = NotionExampleOperations.write(context, operation, request);
            if (!"updated".equals(result.getBranch()))
                return StepDecision.forceFail("Notion page update selected " + result.getBranch());
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
