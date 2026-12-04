// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;

final class AddCommentOperation extends ConfluenceMutation<AddCommentInput, AddCommentOutput> {
    AddCommentOperation(ConfluenceClient client) {
        super(client, "addComment");
    }

    @Override public MutationAttempt<AddCommentOutput> invoke(Call call, AddCommentInput input)
            throws InterruptedException {
        AddCommentInput request = input == null ? new AddCommentInput("", "", "") : input;
        AddCommentOutput requested = new AddCommentOutput(request.pageId.trim(), "", null, false);
        String storage;
        try {
            if (!ConfluencePages.isId(requested.pageId)) throw new IllegalArgumentException("pageId must be numeric");
            storage = ConfluenceWrittenBody.convert(request.body, request.bodyFormat);
        } catch (IllegalArgumentException invalid) {
            return defect(requested, FailureKind.VALIDATION, invalid.getMessage());
        }

        Fence fence;
        try {
            fence = new Fence(call, definition().getStepDefaults().getExecuteMethodTimeout(),
                    Fence.DEFAULT_WRITE_WINDOW_FRACTION, call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return defect(requested, FailureKind.LOCAL_DEFECT, "The Confluence comment checkpoint could not start");
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED) return checkpointRetry(Duration.ZERO);
        boolean hasPriorSend = decision.getMaximumPriorSends() > 0;
        ConfluenceClient.Session session;
        try {
            session = client.openSession(call);
        } catch (ConfluenceClient.ReadFailure failure) {
            if (decision.getKind() == DecisionKind.SEND_ALLOWED && !hasPriorSend) {
                try {
                    fence.recordNotSent();
                } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                    return checkpointRetry(failure.delay);
                }
            }
            return failure.isRetry() ? retry(failure.kind, failure.getMessage(), failure.delay)
                    : refusalOrUncertain(hasPriorSend, "defect", requested, Receipt.empty(), failure.kind, failure.getMessage());
        }
        CommentCreation creation = new CommentCreation(requested, storage, firstAttemptAt(call).minusSeconds(60));
        boolean recordedId = decision.getMarker() != null && !decision.getMarker().getProviderId().isEmpty();
        if (decision.getKind() != DecisionKind.SEND_ALLOWED || hasPriorSend || recordedId) {
            CommentReadBack read = readBack(session, creation);
            if (read.comment != null) return added(session, creation, read.response, read.comment, true);
            if (read.failure != null) {
                if (read.failure.isRetry()) return retry(read.failure.kind, read.failure.getMessage(), read.failure.delay);
                if (read.failure.kind == FailureKind.NOT_FOUND)
                    return uncertain(creation, session.receipt(read.response, ""), read.failure.kind, read.failure.getMessage());
            }
            if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED || recordedId)
                return uncertain(creation, session.receipt(read.response, ""), FailureKind.TRANSPORT,
                        "The page does not confirm an earlier send of the comment");
        }
        return dispatch(fence, session, creation, hasPriorSend);
    }

    private MutationAttempt<AddCommentOutput> dispatch(Fence fence, ConfluenceClient.Session session,
            CommentCreation creation, boolean hasPriorSend) throws InterruptedException {
        byte[] payload = creation.payload();
        ConfluenceClient.Exchange response;
        try {
            response = fence.dispatch(deadline -> session.write("POST", "/wiki/api/v2/footer-comments", payload, deadline));
        } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
            return checkpointRetry(Duration.ZERO);
        } catch (DispatchNotAllowedException invalid) {
            return refusalOrUncertain(hasPriorSend, "defect", creation.requested, Receipt.empty(),
                    FailureKind.LOCAL_DEFECT, "Confluence comment dispatch was not allowed");
        } catch (IOException unknown) {
            return settle(FailureKind.TRANSPORT, "The outcome of the Confluence comment is unknown", Duration.ZERO);
        }
        ConfluenceClient.WriteClassification result = response.classifyWrite();
        switch (result.outcome) {
            case ACCEPTED:
                return confirmAccepted(fence, session, creation, response, result.kind);
            case NOT_APPLIED:
                return canResend(fence) ? retry(result.kind, "Confluence did not write the comment", result.retryAfter)
                        : checkpointRetry(result.retryAfter);
            case REFUSED:
                if (!hasPriorSend && !canResend(fence)) return checkpointRetry(Duration.ZERO);
                return refusalOrUncertain(hasPriorSend, response.status == 404 ? "notFound" : "providerRejected",
                        creation.requested, session.receipt(response, ""), result.kind, "Confluence rejected the comment");
            case AMBIGUOUS:
                return settle(result.kind, "The outcome of the Confluence comment is unknown", result.retryAfter);
            default: throw new AssertionError(result.outcome);
        }
    }

    private MutationAttempt<AddCommentOutput> confirmAccepted(Fence fence, ConfluenceClient.Session session,
            CommentCreation creation, ConfluenceClient.Exchange response, FailureKind kind) throws InterruptedException {
        JsonNode document = response.document;
        if (document != null && document.path("id").isTextual() && ConfluencePages.isId(document.path("id").textValue())) {
            try {
                fence.recordProviderId(document.path("id").textValue());
            } catch (CheckpointException | DispatchNotAllowedException unavailable) {
                // The provider already confirmed the comment ID.
            }
            return added(session, creation, response, document, false);
        }
        CommentReadBack read = readBack(session, creation);
        if (read.comment != null) return added(session, creation, read.response, read.comment, true);
        return uncertain(creation, session.receipt(read.response, ""), kind,
                "Confluence accepted the comment but the page does not confirm it");
    }

    private static CommentReadBack readBack(ConfluenceClient.Session session, CommentCreation creation)
            throws InterruptedException {
        ConfluenceClient.Exchange response = null;
        try {
            response = session.get("/wiki/api/v2/pages/" + creation.requested.pageId
                    + "/footer-comments?body-format=storage&limit=25&sort=-created-date");
            JsonNode document = response.readDocument();
            JsonNode results = document.path("results");
            if (results.isArray()) {
                for (JsonNode comment : results) {
                    if (creation.matches(comment)) return new CommentReadBack(response, comment, null);
                }
            }
            return new CommentReadBack(response, null, null);
        } catch (ConfluenceClient.ReadFailure failure) {
            return new CommentReadBack(response, null, failure);
        }
    }

    private static MutationAttempt<AddCommentOutput> added(ConfluenceClient.Session session, CommentCreation creation,
            ConfluenceClient.Exchange response, JsonNode comment, boolean readBack) {
        String id = comment.path("id").textValue();
        return MutationAttempt.branch("added", new AddCommentOutput(creation.requested.pageId, id,
                time(comment), readBack), session.receipt(response, id));
    }

    private MutationAttempt<AddCommentOutput> refusalOrUncertain(boolean hasPriorSend, String branch,
            AddCommentOutput requested, Receipt receipt, FailureKind kind, String message) {
        return hasPriorSend ? MutationAttempt.uncertain(requested, failure(kind, message), receipt)
                : refused(branch, requested, receipt, kind, message);
    }

    private MutationAttempt<AddCommentOutput> uncertain(CommentCreation creation, Receipt receipt,
            FailureKind kind, String message) {
        return MutationAttempt.uncertain(creation.requested, failure(kind, message), receipt);
    }

    private MutationAttempt<AddCommentOutput> checkpointRetry(Duration delay) {
        return retry(FailureKind.AVAILABILITY, "The Confluence comment checkpoint is unavailable", delay);
    }

    private static boolean canResend(Fence fence) throws InterruptedException {
        try {
            fence.recordCanResend();
            return true;
        } catch (CheckpointException | DispatchNotAllowedException unavailable) {
            return false;
        }
    }

    private static Rfc3339NanoTimestamp time(JsonNode comment) {
        return ConfluencePages.timestamp(comment.path("version").path("createdAt").asText(""));
    }

    private static final class CommentCreation {
        final AddCommentOutput requested;
        final String storage;
        final Instant earliest;
        final String comparison;

        CommentCreation(AddCommentOutput requested, String storage, Instant earliest) {
            this.requested = requested;
            this.storage = storage;
            this.earliest = earliest;
            this.comparison = ConfluenceWrittenBody.comparison(storage);
        }

        byte[] payload() {
            ObjectNode request = ConfluenceClient.JSON.createObjectNode().put("pageId", requested.pageId);
            request.putObject("body").put("representation", "storage").put("value", storage);
            return request.toString().getBytes(StandardCharsets.UTF_8);
        }

        boolean matches(JsonNode comment) {
            JsonNode id = comment.path("id");
            JsonNode value = comment.path("body").path("storage").path("value");
            if (!id.isTextual() || !ConfluencePages.isId(id.textValue()) || !value.isTextual()) return false;
            try {
                return !time(comment).toOffsetDateTime().toInstant().isBefore(earliest)
                        && ConfluenceWrittenBody.comparison(value.textValue()).equals(comparison);
            } catch (DateTimeException | IllegalArgumentException invalid) {
                return false;
            }
        }
    }

    private static final class CommentReadBack {
        final ConfluenceClient.Exchange response;
        final JsonNode comment;
        final ConfluenceClient.ReadFailure failure;

        CommentReadBack(ConfluenceClient.Exchange response, JsonNode comment, ConfluenceClient.ReadFailure failure) {
            this.response = response;
            this.comment = comment;
            this.failure = failure;
        }
    }
}
