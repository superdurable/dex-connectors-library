// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import io.superdurable.dexconnectors.notion.NotionClient.RequestFailure;
import io.superdurable.dexconnectors.notion.NotionClient.Response;
import io.superdurable.dexconnectors.notion.NotionClient.Session;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.util.Collections;

final class GetPageOperation implements Query<GetPageInput, GetPageOutput> {
    private static final String OPERATION = "getPage";
    private static final GetPageOutput EMPTY = new GetPageOutput(NotionPage.empty(), PageContent.empty());
    private final NotionClient client;

    GetPageOperation(NotionClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return NotionClient.queryDefinition(OPERATION);
    }

    @Override
    public QueryAttempt<GetPageOutput> invoke(Call call, GetPageInput input) throws InterruptedException {
        try {
            String pageId = pageId(input.pageId);
            int maxBlocks = bound(input.maxBlocks, 100, 500);
            int maxCharacters = bound(input.maxTextCharacters, 20_000, 100_000);
            Session session = client.openRead(call);
            Response response = session.read("GET", "/pages/" + pageId, Collections.emptyMap(), null, pageId);
            Receipt receipt = response.receipt(pageId);
            NotionPage page = decode(response, receipt);
            PageContent content = input.skipContent ? PageContent.empty()
                    : PageContentReader.read(session, page.id, receipt, maxBlocks, maxCharacters);
            return QueryAttempt.branch("found", new GetPageOutput(page, content), receipt, null);
        } catch (RequestFailure failure) {
            return failure.query(OPERATION, failure.branch, EMPTY);
        }
    }

    private static String pageId(String value) throws RequestFailure {
        try {
            return NotionRecords.id(value);
        } catch (IllegalArgumentException invalid) {
            throw RequestFailure.invalidInput();
        }
    }

    private static int bound(long requested, int fallback, int max) throws RequestFailure {
        if (requested == 0) return fallback;
        if (requested < 1 || requested > max) throw RequestFailure.invalidInput();
        return (int) requested;
    }

    private static NotionPage decode(Response response, Receipt receipt) throws RequestFailure {
        try {
            return NotionPageReader.decode(NotionClient.JSON.readTree(response.body));
        } catch (IOException | IllegalArgumentException malformed) {
            throw RequestFailure.malformed(receipt);
        }
    }
}
