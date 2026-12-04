// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.notion.NotionClient.RequestFailure;
import io.superdurable.dexconnectors.notion.NotionClient.Response;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import java.io.IOException;
import java.time.Duration;

final class UpdatePagePropertiesOperation implements Mutation<UpdatePagePropertiesInput, UpdatePagePropertiesOutput> {
    private static final String OPERATION = "updatePageProperties";
    private static final UpdatePagePropertiesOutput EMPTY = new UpdatePagePropertiesOutput(NotionPage.empty());
    private final NotionClient client;

    UpdatePagePropertiesOperation(NotionClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return NotionClient.mutationDefinition(OPERATION);
    }

    @Override
    public String idempotencyKey(CallId callId, UpdatePagePropertiesInput input) {
        return callId.value();
    }

    @Override
    public MutationAttempt<UpdatePagePropertiesOutput> invoke(Call call, UpdatePagePropertiesInput input)
            throws InterruptedException {
        try {
            String pageId;
            ObjectNode body = NotionClient.JSON.createObjectNode();
            try {
                pageId = NotionRecords.id(input.pageId);
                if (input.properties.isEmpty()) throw new IllegalArgumentException("At least one property is required");
                body.set("properties", PropertyValuesEncoder.properties(input.properties));
            } catch (IllegalArgumentException invalid) {
                throw RequestFailure.invalidInput().withMessage("Check the Notion page ID and property values.");
            }
            Response response = client.openWrite(call).updateProperties(pageId, body);
            NotionPage page = decode(response, pageId);
            return MutationAttempt.branch("updated", new UpdatePagePropertiesOutput(page), response.receipt(pageId), null);
        } catch (RequestFailure failure) {
            return failure.mutation(OPERATION, EMPTY);
        }
    }

    private static NotionPage decode(Response response, String pageId) throws RequestFailure {
        try {
            NotionPage page = NotionPageReader.decode(NotionClient.JSON.readTree(response.body));
            if (pageId.equals(page.id)) return page;
        } catch (IOException | IllegalArgumentException invalid) {
            // A malformed success response retries the same absolute update.
        }
        throw RequestFailure.retry(FailureKind.PROTOCOL, Duration.ZERO)
                .withMessage("Notion accepted the update but returned an unusable page.");
    }
}
