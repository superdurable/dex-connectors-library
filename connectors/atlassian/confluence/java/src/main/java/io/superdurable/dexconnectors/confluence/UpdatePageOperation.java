// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static io.superdurable.dexconnectors.confluence.ConfluencePages.text;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

final class UpdatePageOperation extends ConfluenceMutation<UpdatePageInput, UpdatePageOutput> {
    UpdatePageOperation(ConfluenceClient client) {
        super(client, "updatePage");
    }

    @Override public MutationAttempt<UpdatePageOutput> invoke(Call call, UpdatePageInput input)
            throws InterruptedException {
        UpdatePageInput request = input == null ? new UpdatePageInput("", "", "", "", 0, "") : input;
        UpdatePageOutput requested = new UpdatePageOutput(request.pageId.trim(), request.title.trim(), 0, "", false);
        String storage;
        String message = request.versionMessage.trim();
        try {
            validate(requested, request.nextVersionNumber, message);
            storage = ConfluenceWrittenBody.convert(request.body, request.bodyFormat);
        } catch (IllegalArgumentException invalid) {
            return defect(requested, FailureKind.VALIDATION, invalid.getMessage());
        }
        ConfluenceClient.Session session;
        try {
            session = client.openSession(call);
        } catch (ConfluenceClient.ReadFailure failure) {
            return readFailure(requested, failure);
        }
        PageUpdate update = new PageUpdate(requested, request.nextVersionNumber,
                versionMarker(call.getIdempotencyKey()));
        return write(session, update, storage, message);
    }

    private MutationAttempt<UpdatePageOutput> write(ConfluenceClient.Session session, PageUpdate update,
            String storage, String message) throws InterruptedException {
        ConfluenceClient.Exchange response = session.write("PUT", update.path, update.payload(storage, message), null);
        ConfluenceClient.WriteClassification result = response.classifyWrite();
        Receipt receipt = session.receipt(response, update.requested.pageId);
        switch (result.outcome) {
            case ACCEPTED:
                try {
                    ConfluencePages.PageIdentity page = ConfluencePages.identity(response.document, "");
                    if (page.version == update.version)
                        return MutationAttempt.branch("updated", update.output(page, update.version, false), receipt);
                } catch (IllegalArgumentException invalid) {
                    // An unusable response does not settle the write.
                }
                break;
            case NOT_APPLIED:
                return retry(result.kind, "Confluence did not update the page", result.retryAfter);
            case REFUSED:
                if (response.status != 400) return refused(response.status == 404 ? "notFound" : "providerRejected",
                        update.requested, receipt, result.kind, "Confluence rejected the page update");
                break;
            case AMBIGUOUS:
                break;
            default: throw new AssertionError(result.outcome);
        }
        return reconcile(session, update, result);
    }

    private MutationAttempt<UpdatePageOutput> reconcile(ConfluenceClient.Session session, PageUpdate update,
            ConfluenceClient.WriteClassification result) throws InterruptedException {
        ConfluenceClient.Exchange response = null;
        JsonNode document;
        ConfluencePages.PageIdentity page;
        try {
            response = session.get(update.path + "?body-format=storage");
            document = response.readDocument();
            page = ConfluencePages.identity(document, "");
        } catch (ConfluenceClient.ReadFailure failure) {
            if (failure.kind == FailureKind.NOT_FOUND)
                return refused("notFound", update.requested, session.receipt(response, update.requested.pageId),
                        failure.kind, failure.getMessage());
            return settle(failure.kind, failure.getMessage(), failure.delay);
        } catch (IllegalArgumentException invalid) {
            return settle(FailureKind.PROTOCOL, "Confluence returned an invalid page", java.time.Duration.ZERO);
        }
        Receipt receipt = session.receipt(response, update.requested.pageId);
        if (page.version == update.version - 1) {
            return result.outcome == ConfluenceClient.WriteOutcome.REFUSED
                    ? refused("providerRejected", update.requested, receipt, result.kind, "Confluence rejected the page update")
                    : settle(result.kind, "The outcome of the Confluence page update is unknown", result.retryAfter);
        }
        boolean ours = false;
        if (page.version == update.version) {
            ours = document.path("version").path("message").asText("").contains(update.marker);
        } else if (page.version > update.version) {
            try {
                ours = historicalVersionMatches(session, update);
            } catch (ConfluenceClient.ReadFailure failure) {
                if (failure.isRetry()) return retry(failure.kind, failure.getMessage(), failure.delay);
            }
        }
        if (ours) return MutationAttempt.branch("updated", update.output(page, update.version, true), receipt);
        return refused("versionConflict", update.output(page, page.version, false), receipt,
                FailureKind.CONFLICT, "The Confluence page is at a different version");
    }

    private static boolean historicalVersionMatches(ConfluenceClient.Session session, PageUpdate update)
            throws ConfluenceClient.ReadFailure, InterruptedException {
        JsonNode version = session.get(update.path + "/versions/" + update.version).readDocument();
        try {
            return ConfluencePages.integer(version.path("number")) == update.version
                    && text(version.path("message")).contains(update.marker);
        } catch (IllegalArgumentException invalid) {
            return false;
        }
    }

    private static String versionMarker(String idempotencyKey) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(idempotencyKey.getBytes(StandardCharsets.UTF_8));
            StringBuilder marker = new StringBuilder("dex:");
            for (int index = 0; index < 8; index++) {
                marker.append(Character.forDigit((digest[index] >>> 4) & 15, 16));
                marker.append(Character.forDigit(digest[index] & 15, 16));
            }
            return marker.toString();
        } catch (NoSuchAlgorithmException unavailable) {
            throw new AssertionError(unavailable);
        }
    }

    private static void validate(UpdatePageOutput requested, long nextVersion, String message) {
        if (!ConfluencePages.isId(requested.pageId)) throw new IllegalArgumentException("pageId must be numeric");
        validateTitle(requested.title);
        if (nextVersion < 2) throw new IllegalArgumentException("nextVersionNumber must be the current version plus one, at least 2");
        if (PageSearchFilter.length(message) > 200)
            throw new IllegalArgumentException("versionMessage cannot exceed 200 characters");
        if (PageSearchFilter.hasControls(message))
            throw new IllegalArgumentException("versionMessage must be one line without control characters");
    }

    private static final class PageUpdate {
        final UpdatePageOutput requested;
        final long version;
        final String path;
        final String marker;

        PageUpdate(UpdatePageOutput requested, long version, String marker) {
            this.requested = requested;
            this.version = version;
            this.path = "/wiki/api/v2/pages/" + requested.pageId;
            this.marker = marker;
        }

        byte[] payload(String storage, String message) {
            String versionMessage = (message.isEmpty() ? "" : message + " ") + "[" + marker + "]";
            ObjectNode payload = ConfluenceClient.JSON.createObjectNode()
                    .put("id", requested.pageId).put("status", "current").put("title", requested.title);
            payload.putObject("body").put("representation", "storage").put("value", storage);
            payload.putObject("version").put("number", version).put("message", versionMessage);
            return payload.toString().getBytes(StandardCharsets.UTF_8);
        }

        UpdatePageOutput output(ConfluencePages.PageIdentity page, long version, boolean readBack) {
            return new UpdatePageOutput(requested.pageId, requested.title, version, page.webUrl, readBack);
        }
    }
}
