// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class QueryProfilesOperation implements Query<QueryProfilesInput, QueriedProfiles> {
    private final MixpanelClient client;
    private static final String OP = "queryProfiles";
    private static final QueriedProfiles EMPTY = new QueriedProfiles(Collections.emptyList());

    QueryProfilesOperation(MixpanelClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return MixpanelClient.definition(OP, QueryDefinition.class);
    }

    @Override
    public QueryAttempt<QueriedProfiles> invoke(Call call, QueryProfilesInput input)
            throws InterruptedException {
        try {
            if (input == null || MixpanelWire.blank(input.distinctID))
                throw new DispatchFailure(FailureKind.VALIDATION, "distinctID is required");
            byte[] form =
                    ("distinct_id=" + MixpanelWire.form(input.distinctID))
                            .getBytes(StandardCharsets.UTF_8);
            String body =
                    MixpanelWire.utf8(
                            client.send(
                                    call,
                                    OP,
                                    "POST",
                                    client.config.queryBaseUrl
                                            + "/engage?project_id="
                                            + client.config.projectId,
                                    form,
                                    "application/x-www-form-urlencoded"));
            MixpanelWire.ProfilePage page = PROFILE_READER.readValue(body);
            if (page == null
                    || !"ok".equals(page.status)
                    || page.results == null
                    || page.results.size() > 1) throw new IOException();
            if (page.results.isEmpty())
                return QueryAttempt.branch("queried", EMPTY, Receipt.empty());
            MixpanelWire.ProfileRow row = page.results.get(0);
            if (row == null || row.identity == null || row.identity.isEmpty())
                throw new DispatchFailure(
                        FailureKind.PROTOCOL, "Mixpanel returned an invalid profile identity");
            return QueryAttempt.branch(
                    "queried",
                    new QueriedProfiles(Collections.singletonList(row.identity)),
                    Receipt.empty());
        } catch (DispatchFailure error) {
            return error.query(OP, EMPTY);
        } catch (IOException malformed) {
            return new DispatchFailure(
                            FailureKind.PROTOCOL,
                            "Mixpanel returned an invalid profile query response")
                    .query(OP, EMPTY);
        }
    }

    private static final ObjectReader PROFILE_READER =
            MixpanelClient.JSON
                    .copy()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                    .readerFor(MixpanelWire.ProfilePage.class);
}
