// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static io.superdurable.dexconnectors.confluence.ConfluencePages.encodeQuery;
import static io.superdurable.dexconnectors.confluence.ConfluencePages.text;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dex.Context;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;

final class CreatePageOperation extends ConfluenceMutation<CreatePageInput, CreatePageOutput> {
    private static final String PAGES = "/wiki/api/v2/pages";

    CreatePageOperation(ConfluenceClient client) {
        super(client, "createPage");
    }

    @Override public MutationAttempt<CreatePageOutput> invoke(Call call, CreatePageInput input)
            throws InterruptedException {
        CreatePageInput request = input == null ? new CreatePageInput("", "", "", "", "", "") : input;
        CreatePageOutput requested = new CreatePageOutput("", request.title.trim(), request.spaceId.trim(),
                request.spaceKey.trim(), request.parentPageId.trim(), 0, "", false);
        String storage;
        try {
            validate(requested);
            storage = ConfluenceWrittenBody.convert(request.body, request.bodyFormat);
        } catch (IllegalArgumentException invalid) {
            return defect(requested, FailureKind.VALIDATION, invalid.getMessage());
        }
        Context context = call.getContext();
        if (context == null) return defect(requested, FailureKind.LOCAL_DEFECT, "Confluence create requires a Dex Step");
        ConfluenceClient.Session session;
        try {
            session = client.openSession(call);
        } catch (ConfluenceClient.ReadFailure failure) {
            return readFailure(requested, failure);
        }
        if (requested.spaceId.isEmpty()) {
            try {
                requested = new CreatePageOutput("", requested.title, resolveSpace(session, requested.spaceKey),
                        requested.spaceKey, requested.parentPageId, 0, "", false);
            } catch (ConfluenceClient.ReadFailure failure) {
                if (failure.isRetry()) return retry(failure.kind, failure.getMessage(), failure.delay);
                return refused(failure.kind == FailureKind.NOT_FOUND ? "notFound" : "providerRejected",
                        requested, session.receipt(null, ""), failure.kind, failure.getMessage());
            }
        }

        DispatchPosition previous = DispatchPosition.read(context, firstAttemptAt(call));
        PageCreation creation = new PageCreation(requested, storage, previous.earliest);
        if (previous.hasCheckpoint) {
            MutationAttempt<CreatePageOutput> decision = reconcile(session, creation, lookup(session, requested));
            if (decision != null) return decision;
        }
        try {
            context.recordHeartbeat(ConfluenceClient.JSON.createObjectNode()
                    .put("dispatchedAtUnixMilli", previous.earliest.toEpochMilli()));
        } catch (RuntimeException unavailable) {
            return retry(FailureKind.AVAILABILITY, "The Confluence create checkpoint is unavailable", Duration.ZERO);
        }
        return publish(context, session, creation);
    }

    private MutationAttempt<CreatePageOutput> publish(Context context, ConfluenceClient.Session session,
            PageCreation creation) throws InterruptedException {
        ConfluenceClient.Exchange response = session.write("POST", PAGES, creation.payload(), null);
        ConfluenceClient.WriteClassification result = response.classifyWrite();
        switch (result.outcome) {
            case ACCEPTED:
                try {
                    ConfluencePages.PageIdentity page = ConfluencePages.identity(response.document, "");
                    return MutationAttempt.branch("created", creation.output(page, false), session.receipt(response, page.id));
                } catch (IllegalArgumentException unusable) {
                    // Confluence acknowledged the write, so look it up before sending again.
                    break;
                }
            case NOT_APPLIED:
                try {
                    context.recordHeartbeat(null);
                } catch (RuntimeException unavailable) {
                    // Keeping the claim causes a safe title lookup on the next attempt.
                }
                return retry(result.kind, "Confluence did not create the page", result.retryAfter);
            case REFUSED:
                if (response.status == 400) {
                    MutationAttempt<CreatePageOutput> decision =
                            reconcile(session, creation, lookup(session, creation.requested));
                    if (decision != null) return decision;
                }
                return refused(response.status == 404 ? "notFound" : "providerRejected",
                        creation.requested, session.receipt(response, ""), result.kind, "Confluence rejected the page create");
            case AMBIGUOUS:
                break;
            default: throw new AssertionError(result.outcome);
        }
        TitleLookup observed = lookup(session, creation.requested);
        if (observed.page != null) return reconcile(session, creation, observed);
        return settle(result.kind, "The outcome of the Confluence page create is unknown", result.retryAfter);
    }

    private MutationAttempt<CreatePageOutput> reconcile(ConfluenceClient.Session session,
            PageCreation creation, TitleLookup observed) {
        if (observed.page != null) {
            boolean confirmed = creation.isOurs(observed.page, observed.document);
            CreatePageOutput output = creation.output(observed.page, confirmed);
            Receipt receipt = session.receipt(observed.response, observed.page.id);
            return confirmed ? MutationAttempt.branch("created", output, receipt)
                    : refused("titleConflict", output, receipt, FailureKind.CONFLICT,
                            "Another page in the space already has this title");
        }
        ConfluenceClient.ReadFailure failure = observed.failure;
        if (failure == null) return null;
        if (failure.kind == FailureKind.NOT_FOUND)
            return refused("notFound", creation.requested, session.receipt(observed.response, ""),
                    failure.kind, failure.getMessage());
        if ("providerRejected".equals(failure.branch)) return null;
        return settle(failure.kind, failure.getMessage(), failure.delay);
    }

    private static TitleLookup lookup(ConfluenceClient.Session session, CreatePageOutput request)
            throws InterruptedException {
        ConfluenceClient.Exchange response = null;
        try {
            String parameters = "?body-format=storage&limit=5&space-id=" + request.spaceId
                    + "&title=" + encodeQuery(request.title);
            response = session.get(PAGES + parameters);
            JsonNode document = response.readDocument();
            JsonNode results = list(document, 5);
            String base = text(document.path("_links").path("base"));
            for (JsonNode row : results) {
                ConfluencePages.PageIdentity page = ConfluencePages.identity(row, base);
                if (page.spaceId.equals(request.spaceId) && page.title.equals(request.title))
                    return new TitleLookup(response, page, row, null);
            }
            return new TitleLookup(response, null, null, null);
        } catch (ConfluenceClient.ReadFailure failure) {
            return new TitleLookup(response, null, null, failure);
        } catch (IllegalArgumentException invalid) {
            return new TitleLookup(response, null, null, ConfluenceClient.ReadFailure.invalid(FailureKind.PROTOCOL));
        }
    }

    private static String resolveSpace(ConfluenceClient.Session session, String key)
            throws ConfluenceClient.ReadFailure, InterruptedException {
        JsonNode document = session.get("/wiki/api/v2/spaces?keys=" + encodeQuery(key) + "&limit=1").readDocument();
        try {
            for (JsonNode row : list(document, Integer.MAX_VALUE)) {
                String id = text(row.path("id"));
                if (key.equalsIgnoreCase(text(row.path("key"))) && ConfluencePages.isId(id)) return id;
            }
        } catch (IllegalArgumentException invalid) {
            throw ConfluenceClient.ReadFailure.invalid(FailureKind.PROTOCOL);
        }
        throw new ConfluenceClient.ReadFailure("notFound", FailureKind.NOT_FOUND, "Confluence space was not found", Duration.ZERO);
    }

    private static JsonNode list(JsonNode document, int maxRows) {
        JsonNode results = document.path("results");
        if (!document.isObject() || (!results.isArray() && !results.isMissingNode() && !results.isNull())
                || results.size() > maxRows) throw new IllegalArgumentException("Confluence returned an invalid list");
        return results;
    }

    private static void validate(CreatePageOutput target) {
        if (target.spaceId.isEmpty() == target.spaceKey.isEmpty())
            throw new IllegalArgumentException("Set exactly one of spaceId and spaceKey");
        if (!target.spaceId.isEmpty() && !ConfluencePages.isId(target.spaceId))
            throw new IllegalArgumentException("spaceId must be numeric");
        if (!target.spaceKey.isEmpty() && !ConfluencePages.isSpaceKey(target.spaceKey))
            throw new IllegalArgumentException("spaceKey must be a space key such as OPS");
        if (!target.parentPageId.isEmpty() && !ConfluencePages.isId(target.parentPageId))
            throw new IllegalArgumentException("parentPageId must be numeric");
        validateTitle(target.title);
    }

    private static final class DispatchPosition {
        final boolean hasCheckpoint;
        final Instant earliest;

        DispatchPosition(boolean hasCheckpoint, Instant earliest) {
            this.hasCheckpoint = hasCheckpoint;
            this.earliest = earliest;
        }

        static DispatchPosition read(Context context, Instant earliest) {
            try {
                if (!context.hasLastHeartbeatValue()) return new DispatchPosition(false, earliest);
                JsonNode value = context.getLastHeartbeatValue(JsonNode.class);
                if (value == null || value.isNull()) return new DispatchPosition(false, earliest);
                long millis = value.path("dispatchedAtUnixMilli").asLong(0);
                if (millis > 0 && Instant.ofEpochMilli(millis).isBefore(earliest)) earliest = Instant.ofEpochMilli(millis);
            } catch (RuntimeException unavailable) {
                // An unreadable checkpoint may follow a send, so look up the title.
            }
            return new DispatchPosition(true, earliest);
        }
    }

    private static final class PageCreation {
        final CreatePageOutput requested;
        final String storage;
        final Instant earliest;

        PageCreation(CreatePageOutput requested, String storage, Instant earliest) {
            this.requested = requested;
            this.storage = storage;
            this.earliest = earliest;
        }

        byte[] payload() {
            ObjectNode payload = ConfluenceClient.JSON.createObjectNode().put("spaceId", requested.spaceId)
                    .put("status", "current").put("title", requested.title);
            if (!requested.parentPageId.isEmpty()) payload.put("parentId", requested.parentPageId);
            payload.putObject("body").put("representation", "storage").put("value", storage);
            return payload.toString().getBytes(StandardCharsets.UTF_8);
        }

        boolean isOurs(ConfluencePages.PageIdentity page, JsonNode document) {
            if (!requested.parentPageId.isEmpty() && !requested.parentPageId.equals(page.parentId)) return false;
            JsonNode body = document.path("body").path("storage").path("value");
            if (!body.isTextual()) return false;
            try {
                io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp time =
                        ConfluencePages.timestamp(text(document.path("createdAt")));
                return !time.isZero() && !time.toOffsetDateTime().toInstant().isBefore(earliest.minusSeconds(60))
                        && ConfluenceWrittenBody.comparison(body.textValue()).equals(ConfluenceWrittenBody.comparison(storage));
            } catch (IllegalArgumentException | DateTimeException invalid) {
                return false;
            }
        }

        CreatePageOutput output(ConfluencePages.PageIdentity page, boolean confirmed) {
            return new CreatePageOutput(page.id, requested.title, page.spaceId, requested.spaceKey,
                    page.parentId, page.version, page.webUrl, confirmed);
        }
    }

    private static final class TitleLookup {
        final ConfluenceClient.Exchange response;
        final ConfluencePages.PageIdentity page;
        final JsonNode document;
        final ConfluenceClient.ReadFailure failure;

        TitleLookup(ConfluenceClient.Exchange response, ConfluencePages.PageIdentity page,
                JsonNode document, ConfluenceClient.ReadFailure failure) {
            this.response = response;
            this.page = page;
            this.document = document;
            this.failure = failure;
        }
    }
}
