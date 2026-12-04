// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Optional;

final class HarvestTimerStop extends HarvestUpdate<TimeEntryActionInput, TimeEntry> {
    HarvestTimerStop(HarvestClient client) {
        super(
                client,
                "stopTimeEntry",
                "/time_entries",
                HarvestRecords::timeEntry,
                new TimeEntry(0, null, 0, ""));
    }

    @Override
    public MutationAttempt<TimeEntry> invoke(Call call, TimeEntryActionInput input)
            throws InterruptedException {
        if (input == null || input.id <= 0)
            return failed("defect", FailureKind.VALIDATION, "Invalid Harvest time entry ID");
        String path = "/time_entries/" + input.id;
        if (call.getContext() != null && call.getContext().getAttempt() > 1) {
            Optional<MutationAttempt<TimeEntry>> confirmation = readTimerState(call, path);
            if (confirmation.isPresent()) return confirmation.get();
        }
        return dispatchPatch(call, path + "/stop", null, "stopped");
    }

    private Optional<MutationAttempt<TimeEntry>> readTimerState(Call call, String path)
            throws InterruptedException {
        try (ProviderHttpResponse response =
                client.send("GET", client.resolveCredentials(call), path)) {
            if (response.getStatusCode() == 404)
                return Optional.of(
                        failed(
                                "notFound",
                                FailureKind.NOT_FOUND,
                                "Harvest time entry was not found"));
            if (response.getStatusCode() != 200)
                return Optional.of(
                        retry(
                                FailureKind.AVAILABILITY,
                                "Timer read-back is unavailable",
                                Duration.ZERO));
            byte[] body = response.readBoundedBody(client.byteLimit());
            try {
                JsonNode record =
                        HarvestClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                JsonNode running = HarvestRecords.field(record, "is_running");
                if (running == null || !running.isBoolean())
                    throw new IOException("Missing Harvest timer state");
                if (running.booleanValue()) return Optional.empty();
                return Optional.of(
                        MutationAttempt.branch(
                                "stopped",
                                HarvestRecords.timeEntry(record),
                                Receipt.empty(),
                                null));
            } catch (IOException invalid) {
                return Optional.of(
                        retry(FailureKind.PROTOCOL, "Invalid Harvest timer state", Duration.ZERO));
            }
        } catch (HarvestClient.CredentialFailure failure) {
            return Optional.of(
                    retry(
                            FailureKind.AUTHENTICATION,
                            "Cannot confirm the earlier stop",
                            Duration.ZERO));
        } catch (IOException | BodyTooLargeException unavailable) {
            return Optional.of(
                    retry(FailureKind.TRANSPORT, "Cannot read the timer state", Duration.ZERO));
        }
    }
}
