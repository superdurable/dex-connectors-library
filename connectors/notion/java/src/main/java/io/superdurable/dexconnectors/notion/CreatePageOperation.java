// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.notion.NotionClient.RequestFailure;
import io.superdurable.dexconnectors.notion.NotionClient.Response;
import io.superdurable.dexconnectors.notion.NotionClient.Session;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderTransportException;
import io.superdurable.dexconnectors.sdk.singledispatch.CheckpointException;
import io.superdurable.dexconnectors.sdk.singledispatch.DecisionKind;
import io.superdurable.dexconnectors.sdk.singledispatch.DispatchDecision;
import io.superdurable.dexconnectors.sdk.singledispatch.DispatchNotAllowedException;
import io.superdurable.dexconnectors.sdk.singledispatch.Fence;
import io.superdurable.dexconnectors.sdk.singledispatch.InsufficientAttemptTimeException;
import io.superdurable.dexconnectors.sdk.singledispatch.Marker;
import io.superdurable.dexconnectors.sdk.singledispatch.WriteWindowTimeoutException;
import java.io.IOException;
import java.time.Duration;
import java.time.Instant;
import java.util.Collections;
import java.util.regex.Pattern;

final class CreatePageOperation implements Mutation<CreatePageInput, CreatePageOutput> {
    private static final String OPERATION = "createPage";
    private static final int BODY_CHARACTER_LIMIT = 50_000;
    private static final Pattern PARAGRAPHS = Pattern.compile("\\n[ \\t]*\\n[ \\t\\n\\r\\f]*");
    private static final Pattern TRAILING_PARAGRAPH_SPACES = Pattern.compile("[ \\t\\n]+\\z");
    private static final CreatePageOutput EMPTY = new CreatePageOutput("", "", null, false);

    private final NotionClient client;

    CreatePageOperation(NotionClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return NotionClient.mutationDefinition(OPERATION);
    }

    @Override
    public String idempotencyKey(CallId callId, CreatePageInput input) {
        return callId.value();
    }

    @Override
    public MutationAttempt<CreatePageOutput> invoke(Call call, CreatePageInput input) throws InterruptedException {
        Fence fence;
        try {
            fence = new Fence(call, definition().getStepDefaults().getExecuteMethodTimeout(),
                    Fence.DEFAULT_WRITE_WINDOW_FRACTION, call.getMaxSends());
        } catch (IllegalArgumentException invalid) {
            return RequestFailure.terminal("defect", FailureKind.LOCAL_DEFECT, Receipt.empty())
                    .withMessage("The Notion page dispatch fence could not be initialized.").mutation(OPERATION, EMPTY);
        }
        DispatchDecision decision = fence.decide();
        if (decision.getKind() == DecisionKind.FAIL_CLOSED)
            return retry(FailureKind.AVAILABILITY, Duration.ZERO, "The Notion dispatch checkpoint could not be read.");
        Marker marker = decision.getMarker();
        if (marker != null && call.getId().equals(marker.getCallId()) && !marker.getProviderId().isEmpty())
            return readSavedPage(call, marker.getProviderId());
        if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED)
            return uncertain(EMPTY, FailureKind.PROTOCOL, Receipt.empty(),
                    "Notion page creations reached the send cap without a confirmable page ID.");
        boolean hasEarlierSend = decision.getMaximumPriorSends() > 0;
        boolean mayResend = decision.getMaximumPriorSends() + 1 < call.getMaxSends();
        CreateRequest request;
        try {
            request = new CreateRequest(input);
        } catch (IllegalArgumentException invalid) {
            return RequestFailure.invalidInput().withMessage("Check the Notion destination, properties and page body.")
                    .mutation(OPERATION, EMPTY);
        }
        SendAttempt attempt = new SendAttempt(fence, hasEarlierSend, mayResend);
        Session session;
        try {
            session = client.openCreate(call);
        } catch (RequestFailure failure) {
            return attempt.beforeSend(failure, true);
        }
        String dataSourceId;
        try {
            dataSourceId = request.selection.resolve(session);
        } catch (RequestFailure failure) {
            return attempt.beforeSend(failure, false);
        }
        CreatePageOutput pending = new CreatePageOutput(dataSourceId, "", null, false);
        byte[] payload;
        try {
            payload = NotionClient.encodePayload(request.payload(dataSourceId));
        } catch (RequestFailure failure) {
            return hasEarlierSend ? attempt.unknown(pending, failure.kind, Duration.ZERO, failure.receipt)
                    : failure.mutation(OPERATION, pending);
        }
        return attempt.dispatch(session, pending, payload);
    }

    private MutationAttempt<CreatePageOutput> readSavedPage(Call call, String saved) throws InterruptedException {
        String pageId = tryId(saved);
        if (pageId.isEmpty())
            return uncertain(EMPTY, FailureKind.PROTOCOL, Receipt.empty(), "The Notion checkpoint contains an invalid page ID.");
        CreatePageOutput pending = new CreatePageOutput("", pageId, null, false);
        Receipt receipt = Receipt.newBuilder().providerObjectId(pageId).build();
        try {
            return confirmPage(client.openCreate(call), pending, receipt, true);
        } catch (RequestFailure failure) {
            if (failure.isRetry()) return failure.mutation(OPERATION, pending);
            return uncertain(pending, failure.kind, receipt, "Reconnect Notion to read back the accepted page.");
        }
    }

    private static MutationAttempt<CreatePageOutput> confirmPage(
            Session session, CreatePageOutput pending, Receipt receipt, boolean checkpointSaved) {
        Receipt correlated = receipt.toBuilder().providerObjectId(pending.pageId).build();
        try {
            Response response = session.read("GET", "/pages/" + pending.pageId, Collections.emptyMap(), null, pending.pageId);
            NotionPage page = decodePage(response);
            if (page != null && pending.pageId.equals(page.id)) {
                String source = "data_source_id".equals(page.parent.type) ? page.parent.id : pending.dataSourceId;
                return created(new CreatePageOutput(source, page.id, page, pending.confirmedAfterTimeout), correlated);
            }
        } catch (RequestFailure failure) {
            if (checkpointSaved && failure.isRetry()) return failure.mutation(OPERATION, pending);
        }
        return uncertain(pending, FailureKind.PROTOCOL, correlated,
                "Notion accepted the page but read-back could not confirm it.");
    }

    private static MutationAttempt<CreatePageOutput> created(CreatePageOutput value, Receipt receipt) {
        return MutationAttempt.branch("created", value, receipt.toBuilder().providerObjectId(value.pageId).build(), null);
    }

    private static MutationAttempt<CreatePageOutput> retry(FailureKind kind, Duration delay, String message) {
        return MutationAttempt.retry(new Failure(kind, NotionClient.ID, OPERATION, message), delay);
    }

    private static MutationAttempt<CreatePageOutput> uncertain(
            CreatePageOutput value, FailureKind kind, Receipt receipt, String message) {
        return MutationAttempt.uncertain(value, new Failure(kind, NotionClient.ID, OPERATION, message), receipt);
    }

    private static NotionPage decodePage(Response response) {
        try {
            return NotionPageReader.decode(NotionClient.JSON.readTree(response.body));
        } catch (IOException | IllegalArgumentException invalid) {
            return null;
        }
    }

    private static String tryId(String id) {
        try {
            return NotionRecords.id(id);
        } catch (IllegalArgumentException invalid) {
            return "";
        }
    }

    private final class SendAttempt {
        private final Fence fence;
        private final boolean hasEarlierSend;
        private final boolean mayResend;

        SendAttempt(Fence fence, boolean hasEarlierSend, boolean mayResend) {
            this.fence = fence;
            this.hasEarlierSend = hasEarlierSend;
            this.mayResend = mayResend;
        }

        MutationAttempt<CreatePageOutput> beforeSend(RequestFailure failure, boolean credentials) {
            if (hasEarlierSend && !failure.isRetry()) return failure.uncertain(OPERATION, EMPTY);
            if (!hasEarlierSend && (credentials || failure.isRetry())) {
                try {
                    fence.recordNotSent();
                } catch (RuntimeException checkpoint) {
                    return retry(FailureKind.AVAILABILITY, Duration.ZERO, "The Notion dispatch checkpoint could not be recorded.");
                }
            }
            return failure.mutation(OPERATION, EMPTY);
        }

        MutationAttempt<CreatePageOutput> dispatch(Session session, CreatePageOutput pending, byte[] payload)
                throws InterruptedException {
            Response response;
            try {
                CreateSend sender = new CreateSend(session, payload);
                response = fence.dispatch(sender::send);
            } catch (CheckpointException | InsufficientAttemptTimeException unavailable) {
                return retry(FailureKind.TRANSPORT, Duration.ZERO, "The Notion dispatch checkpoint or attempt budget is unavailable.");
            } catch (DispatchNotAllowedException denied) {
                return unknown(pending, FailureKind.PROTOCOL, Duration.ZERO, Receipt.empty());
            } catch (AddressRefusalException notSent) {
                return unprocessed(FailureKind.TRANSPORT, Duration.ZERO);
            } catch (ProviderTransportException transport) {
                if (transport.isProvablyNotSent()) return unprocessed(FailureKind.TRANSPORT, Duration.ZERO);
                return unknown(pending, FailureKind.TRANSPORT, Duration.ZERO, Receipt.empty());
            } catch (WriteWindowTimeoutException timeout) {
                if (timeout.getObservedStatus() == null)
                    return unknown(pending, FailureKind.TRANSPORT, Duration.ZERO, Receipt.empty());
                response = session.unreadable(timeout.getObservedStatus());
            } catch (IOException unavailable) {
                return unknown(pending, FailureKind.TRANSPORT, Duration.ZERO, Receipt.empty());
            }
            return classify(session, pending, response);
        }

        private MutationAttempt<CreatePageOutput> classify(Session session, CreatePageOutput pending, Response response) {
            Receipt receipt = response.receipt("");
            if (response.status >= 200 && response.status < 300) return accepted(session, pending, response, receipt);
            Duration delay = client.retryDelay(response);
            if (response.status == 429 && !response.isBlockedRateLimit()) return unprocessed(FailureKind.RATE_LIMIT, delay);
            if (response.bodyFailure == FailureKind.TRANSPORT || response.bodyFailure == FailureKind.RESPONSE_TOO_LARGE)
                return unknown(pending, FailureKind.TRANSPORT, delay, receipt);
            if (response.status == 503) {
                String saved = tryId(response.errorToken("/additional_data/committed_resource_id"));
                if (!saved.isEmpty()) return confirm(session, pending, saved, receipt, true);
            }
            RequestFailure refusal = response.writeRefusal("");
            if (refusal != null) {
                if (hasEarlierSend)
                    return uncertain(pending, refusal.kind, receipt, "An earlier Notion attempt may have created the page.");
                try {
                    fence.recordCanResend();
                } catch (RuntimeException checkpoint) {
                    return retry(FailureKind.AVAILABILITY, Duration.ZERO, "The Notion refusal checkpoint could not be recorded.");
                }
                return refusal.mutation(OPERATION, pending);
            }
            FailureKind kind = response.status == 409 ? FailureKind.CONFLICT : FailureKind.AVAILABILITY;
            return unknown(pending, kind, delay, receipt);
        }

        private MutationAttempt<CreatePageOutput> accepted(
                Session session, CreatePageOutput pending, Response response, Receipt receipt) {
            if (response.bodyFailure != null)
                return uncertain(pending, response.bodyFailure, receipt, "Notion accepted the page but the response is unusable.");
            NotionPage page = decodePage(response);
            if (page != null) {
                checkpointId(page.id);
                return created(new CreatePageOutput(pending.dataSourceId, page.id, page, false), receipt);
            }
            String pageId = acceptedPageId(response);
            if (!pageId.isEmpty()) return confirm(session, pending, pageId, receipt, false);
            return uncertain(pending, FailureKind.PROTOCOL, receipt, "Notion accepted the page without a confirmable ID.");
        }

        private MutationAttempt<CreatePageOutput> confirm(
                Session session, CreatePageOutput pending, String pageId, Receipt receipt, boolean confirmedAfterTimeout) {
            boolean saved = checkpointId(pageId);
            return confirmPage(session, new CreatePageOutput(pending.dataSourceId, pageId, null, confirmedAfterTimeout), receipt, saved);
        }

        private boolean checkpointId(String pageId) {
            try {
                fence.recordProviderId(pageId);
                return true;
            } catch (RuntimeException checkpoint) {
                // This attempt may still confirm the page by reading it back.
                return false;
            }
        }

        private MutationAttempt<CreatePageOutput> unprocessed(FailureKind kind, Duration delay) {
            try {
                fence.recordCanResend();
            } catch (RuntimeException checkpoint) {
                return retry(FailureKind.AVAILABILITY, delay, "The Notion retry checkpoint could not be recorded.");
            }
            return retry(kind, delay, "Notion did not process the page creation.");
        }

        private MutationAttempt<CreatePageOutput> unknown(
                CreatePageOutput pending, FailureKind kind, Duration delay, Receipt receipt) {
            String message = "The Notion page creation outcome is unknown.";
            return mayResend ? retry(kind, delay, message) : uncertain(pending, kind, receipt, message);
        }
    }

    private static String acceptedPageId(Response response) {
        try {
            JsonNode value = NotionRecords.object(NotionClient.JSON.readTree(response.body));
            return "page".equals(NotionRecords.text(value, "object"))
                    ? tryId(NotionRecords.text(value, "id")) : "";
        } catch (IOException | IllegalArgumentException invalid) {
            return "";
        }
    }

    private static final class CreateSend {
        private final Session session;
        private final byte[] payload;

        CreateSend(Session session, byte[] payload) {
            this.session = session;
            this.payload = payload;
        }

        Response send(Instant deadline) throws IOException {
            return session.createPage(payload, deadline);
        }
    }

    private static final class CreateRequest {
        final DataSourceSelection selection;
        private final ObjectNode properties;
        private final ArrayNode children;

        CreateRequest(CreatePageInput input) {
            selection = new DataSourceSelection(input.dataSourceId, input.databaseId);
            properties = PropertyValuesEncoder.properties(input.properties);
            children = bodyParagraphs(input.bodyText);
        }

        ObjectNode payload(String dataSourceId) {
            ObjectNode body = NotionClient.JSON.createObjectNode();
            body.putObject("parent").put("type", "data_source_id").put("data_source_id", dataSourceId);
            body.set("properties", properties);
            if (!children.isEmpty()) body.set("children", children);
            return body;
        }
    }

    static ArrayNode bodyParagraphs(String plainText) {
        if (plainText.codePointCount(0, plainText.length()) > BODY_CHARACTER_LIMIT)
            throw new IllegalArgumentException("Notion body text is at most 50,000 characters");
        String text = NotionRecords.trim(plainText.replace("\r\n", "\n"));
        ArrayNode children = NotionClient.JSON.createArrayNode();
        if (text.isEmpty()) return children;
        String[] paragraphs = PARAGRAPHS.split(text, -1);
        if (paragraphs.length > 100) throw new IllegalArgumentException("Notion body accepts at most 100 paragraphs");
        for (String paragraph : paragraphs) {
            String content = TRAILING_PARAGRAPH_SPACES.matcher(paragraph).replaceFirst("");
            children.addObject().put("object", "block").put("type", "paragraph").putObject("paragraph")
                    .set("rich_text", PropertyValuesEncoder.richText(content, BODY_CHARACTER_LIMIT));
        }
        return children;
    }
}
