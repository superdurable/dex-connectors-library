// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.TextNode;
import java.util.Collections;
import java.util.List;
import java.util.LinkedHashMap;
import java.util.Map;
import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;

/** Create or update a contact using its email address. */
public final class UpsertRecordFlow implements Flow<UpsertRecordFlow.Request> {
    private final Mutation<UpsertRecordInput, UpsertRecordOutput> operation;

    /** Bind the Zoho CRM mutation when registering the Flow. */
    public UpsertRecordFlow(Mutation<UpsertRecordInput, UpsertRecordOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaZohoCrmUpsertRecord";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new UpsertContact(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Contact email used as the duplicate-check field. */
        public String email;

        /** Contact last name. */
        public String lastName;

        /** Optional automation names. An empty list uses provider defaults. */
        public List<String> triggers;

        /** True to skip all automation. */
        public boolean shouldSkipAutomation;
    }

    // dex:group group-id:zoho-crm group-label:"Zoho CRM"
    // dex:explanation text:"Create or update a contact using its email address."
    public static final class UpsertContact implements Step<Request> {
        private final Mutation<UpsertRecordInput, UpsertRecordOutput> operation;

        UpsertContact(Mutation<UpsertRecordInput, UpsertRecordOutput> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return ZohoExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            Map<String, JsonNode> fields = new LinkedHashMap<>();
            fields.put("Email", TextNode.valueOf(input.email));
            fields.put("Last_Name", TextNode.valueOf(input.lastName));
            UpsertRecordInput write = new UpsertRecordInput("Contacts", Collections.singletonList("Email"),
                    fields, input.triggers, input.shouldSkipAutomation);
            MutationResult<UpsertRecordOutput> result = ZohoExampleOperations.write(context, operation, write);
            if (!"upserted".equals(result.getBranch())) {
                return StepDecision.forceFail("Zoho CRM upsertRecord selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
