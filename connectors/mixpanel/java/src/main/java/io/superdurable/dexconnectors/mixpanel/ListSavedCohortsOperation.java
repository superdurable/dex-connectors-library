// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;

import java.io.*;
import java.time.*;
import java.util.*;

final class ListSavedCohortsOperation implements Query<ListSavedCohortsInput, SavedCohorts> {
    private final MixpanelClient client;
    private static final String OP = "listSavedCohorts";
    private static final SavedCohorts EMPTY = new SavedCohorts(Collections.emptyList());

    ListSavedCohortsOperation(MixpanelClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return MixpanelClient.definition(OP, QueryDefinition.class);
    }

    @Override
    public QueryAttempt<SavedCohorts> invoke(Call call, ListSavedCohortsInput input)
            throws InterruptedException {
        try {
            if (input == null || input.limit < 1 || input.limit > 1000)
                throw new DispatchFailure(
                        FailureKind.VALIDATION, "limit must be from 1 through 1000");
            byte[] body =
                    client.send(
                            call,
                            OP,
                            "POST",
                            client.config.queryBaseUrl
                                    + "/cohorts/list?project_id="
                                    + client.config.projectId,
                            null,
                            null);
            JsonNode rows = MixpanelWire.read(MixpanelWire.utf8(body));
            if (!rows.isArray()) throw new IOException();
            List<SavedCohort> cohorts = new ArrayList<>();
            boolean invalidMetadata = false;
            for (JsonNode row : rows) {
                long id = MixpanelWire.integer(row, "id"),
                        count = MixpanelWire.integer(row, "count");
                String name = MixpanelWire.text(row, "name");
                invalidMetadata |= id <= 0 || name.isEmpty() || count < 0;
                if (cohorts.size() < input.limit) cohorts.add(new SavedCohort(id, name, count));
            }
            if (invalidMetadata)
                throw new DispatchFailure(
                        FailureKind.PROTOCOL, "Mixpanel returned invalid cohort metadata");
            return QueryAttempt.branch("listed", new SavedCohorts(cohorts), Receipt.empty());
        } catch (DispatchFailure error) {
            return error.query(OP, EMPTY);
        } catch (IOException malformed) {
            return new DispatchFailure(
                            FailureKind.PROTOCOL, "Mixpanel returned invalid saved cohorts")
                    .query(OP, EMPTY);
        }
    }
}
