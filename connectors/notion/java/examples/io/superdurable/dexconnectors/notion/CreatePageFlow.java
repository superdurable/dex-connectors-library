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

/** Create a titled row in a database data source shared with the Notion connection. */
public final class CreatePageFlow implements Flow<CreatePageFlow.Request> {
    private final Mutation<CreatePageInput, CreatePageOutput> operation;

    /** Bind the Notion Mutation when registering the Flow. */
    public CreatePageFlow(Mutation<CreatePageInput, CreatePageOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaNotionCreatePage";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new CreateDatabaseRowStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Data source or database selection and the new page's content. */
    public static final class Request {
        /** Data source ID. */
        public String dataSourceId;
        /** Database ID or link, when the database has exactly one data source. */
        public String databaseId;
        /** Initial title. */
        public String title;
        /** Optional title column name. Blank uses Notion's stable title property ID. */
        public String titleProperty;
        /** Optional plain-text page body. */
        public String bodyText;
    }

    // dex:group group-id:notion group-label:"Notion"
    // dex:explanation text:"Create a Notion row with a durable send cap and read back a known page ID."
    public static final class CreateDatabaseRowStep implements Step<Request> {
        private final Mutation<CreatePageInput, CreatePageOutput> operation;

        CreateDatabaseRowStep(Mutation<CreatePageInput, CreatePageOutput> operation) {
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
            CreatePageInput request = new CreatePageInput(input.dataSourceId, input.databaseId,
                    Collections.singletonMap(property, PropertyValue.title(input.title)), input.bodyText);
            MutationResult<CreatePageOutput> result = NotionExampleOperations.write(context, operation, request);
            if (!"created".equals(result.getBranch()))
                return StepDecision.forceFail("Notion creation selected " + result.getBranch());
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
