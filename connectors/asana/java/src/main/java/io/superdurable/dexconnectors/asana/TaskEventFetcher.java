// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.pollingtrigger.TriggerCredentialCalls;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class TaskEventFetcher {
    private static final String EVENT_FIELDS =
            "action,created_at,user.name,resource.name,resource.resource_type,"
                + "resource.resource_subtype,parent.name,parent.resource_type,change.field,change.action,"
                + "change.new_value,change.added_value,change.removed_value";
    private final AsanaClient client;
    private final String projectId;
    private final Call credentialCall;

    TaskEventFetcher(AsanaClient client, ConnectionRef connection, String projectId) {
        if (!AsanaQueries.gid(projectId))
            throw new IllegalArgumentException("Invalid Asana project gid");
        this.client = client;
        this.projectId = projectId;
        credentialCall =
                TriggerCredentialCalls.newTriggerCredentialCall(
                        connection, new TriggerRef("asana", "taskChanged"));
    }

    Page fetch(String cursor) throws IOException, InterruptedException {
        String sync = cursor == null ? "" : syncFromCursor(cursor);
        String path =
                "/events?opt_fields="
                        + AsanaQueries.escape(EVENT_FIELDS)
                        + "&resource="
                        + projectId;
        if (!sync.isEmpty()) path += "&sync=" + AsanaQueries.escape(sync);
        SecretString token;
        try {
            token = client.resolveToken(credentialCall);
        } catch (RuntimeException | IOException unavailable) {
            throw new IOException("Asana Trigger credentials unavailable");
        }
        if (token == null
                || token.reveal().isEmpty()
                || !ProviderHttp.isHeaderSafeCredential(token.reveal()))
            throw new IOException("Asana Trigger credentials unavailable");
        try (ProviderHttpResponse response = client.get(path, token)) {
            int status = response.getStatusCode();
            if (status == 429)
                throw new RateLimited(
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now()));
            if (status != 412 && (status < 200 || status >= 300))
                throw new IOException("Asana event stream request failed");
            byte[] body =
                    response.readBoundedBody(
                            status == 412 ? ProviderHttp.MAX_ERROR_BODY_BYTES : client.byteLimit());
            String source = new String(body, StandardCharsets.UTF_8);
            rejectReflection(source, token);
            TaskEventListing listing = TaskEventListing.decode(source);
            rejectReflection(listing.sync, token);
            if (status == 412 && cursor != null) throw new InvalidCursor();

            String next =
                    new String(
                            GoCompatibleJson.encode(
                                    GoCompatibleJson.newObject()
                                            .put("projectId", projectId)
                                            .put("sync", listing.sync)),
                            StandardCharsets.UTF_8);
            if (cursor == null) return new Page(next, Collections.emptyList(), false);
            List<TriggerEvent<TaskChangedEvent>> events =
                    listing.events(projectId, sync, Instant.now());
            for (TriggerEvent<TaskChangedEvent> event : events) {
                if (containsSecret(
                        AsanaClient.JSON.valueToTree(event.getPayload()), token.reveal()))
                    throw new IOException("Asana returned credential material");
            }
            return new Page(next, events, listing.hasMore);
        } catch (RateLimited | InvalidCursor classified) {
            throw classified;
        } catch (IOException | RuntimeException invalid) {
            throw new IOException("Asana event stream request failed");
        }
    }

    private String syncFromCursor(String cursor) throws InvalidCursor {
        try {
            JsonNode position = AsanaClient.JSON.readTree(cursor);
            String sync = AsanaQueries.text(position, "sync");
            if (!sync.isEmpty() && projectId.equals(AsanaQueries.text(position, "projectId")))
                return sync;
        } catch (IOException | RuntimeException malformed) {
            // A foreign or undecodable cursor requires a fresh baseline.
        }
        throw new InvalidCursor();
    }

    private static void rejectReflection(String value, SecretString token) throws IOException {
        if (value.contains(token.reveal()))
            throw new IOException("Asana returned credential material");
    }

    private static boolean containsSecret(JsonNode payload, String secret) {
        if (payload.isTextual()) return payload.textValue().contains(secret);
        for (JsonNode child : payload) {
            if (containsSecret(child, secret)) return true;
        }
        return false;
    }

    static final class Page {
        final String token;
        final List<TriggerEvent<TaskChangedEvent>> events;
        final boolean hasMore;

        Page(String token, List<TriggerEvent<TaskChangedEvent>> events, boolean hasMore) {
            this.token = token;
            this.events = events;
            this.hasMore = hasMore;
        }
    }

    static final class RateLimited extends IOException {
        private static final long serialVersionUID = 1L;
        final Duration retryAfter;

        RateLimited(Duration retryAfter) {
            super("Asana rate limited the event stream");
            this.retryAfter = retryAfter;
        }
    }

    static final class InvalidCursor extends IOException {
        private static final long serialVersionUID = 1L;

        InvalidCursor() {
            super("Asana event cursor is invalid");
        }
    }
}
