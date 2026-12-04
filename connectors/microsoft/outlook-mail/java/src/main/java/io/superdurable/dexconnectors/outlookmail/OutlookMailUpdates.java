// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

final class OutlookMailUpdates {
    private static final String MOVE = "moveMessage";
    private static final String SET_FLAGS = "setMessageFlags";
    private static final MovedMessage EMPTY_MOVE = new MovedMessage("", "", "", false);
    private static final MessageFlags EMPTY_FLAGS = new MessageFlags("", false, "", null, false);

    private OutlookMailUpdates() {}

    static Mutation<MoveMessageInput, MovedMessage> move(OutlookMailClient client) {
        return new MoveMessage(client);
    }

    static Mutation<SetMessageFlagsInput, MessageFlags> setFlags(OutlookMailClient client) {
        return new SetFlags(client);
    }

    private abstract static class Update<I, O> implements Mutation<I, O> {
        final OutlookMailClient client;
        final String operation;
        private final O empty;
        private final MutationDefinition definition;

        Update(OutlookMailClient client, String operation, O empty) {
            this.client = client;
            this.operation = operation;
            this.empty = empty;
            this.definition = OutlookMailClient.mutationDefinition(operation);
        }

        @Override public MutationDefinition definition() { return definition; }

        @Override public String idempotencyKey(CallId id, I input) { return id.value(); }

        MutationAttempt<O> invalidInput(IllegalArgumentException problem) {
            return MutationAttempt.branch("defect", empty, Receipt.empty(),
                    failure(FailureKind.VALIDATION, problem.getMessage()));
        }

        MutationAttempt<O> invalidResponse() {
            return MutationAttempt.retry(failure(FailureKind.PROTOCOL, "Microsoft Graph returned invalid mail data"));
        }

        MutationAttempt<O> terminal(Call call, String id, GraphResponse response) {
            Failure problem = failure(response.failure, "Microsoft Graph could not confirm the mailbox change");
            if (response.outcome == GraphResponse.Outcome.RETRY || response.outcome == GraphResponse.Outcome.INVALID
                    || response.outcome == GraphResponse.Outcome.AMBIGUOUS
                    || response.status != 0 && !isDefiniteRefusal(response.status)) {
                return MutationAttempt.retry(problem, response.retryAfter);
            }
            String branch;
            switch (response.outcome) {
                case MISSING_ITEM: branch = "notFound"; break;
                case DEFECT: branch = "defect"; break;
                default: branch = "providerRejected";
            }
            return MutationAttempt.branch(branch, empty, receipt(call, id, response), problem);
        }

        Failure failure(FailureKind kind, String detail) {
            return new Failure(kind, OutlookMailClient.GRAPH_PROVIDER, operation, detail);
        }

        Receipt receipt(Call call, String id, GraphResponse response) {
            return response.receipt(call, id, client.now());
        }
    }

    private static final class MoveMessage extends Update<MoveMessageInput, MovedMessage> {
        MoveMessage(OutlookMailClient client) { super(client, MOVE, EMPTY_MOVE); }

        @Override public MutationAttempt<MovedMessage> invoke(Call call, MoveMessageInput input)
                throws InterruptedException {
            String id;
            String folderName;
            try {
                if (input == null) throw new IllegalArgumentException("Outlook Mail move input is required");
                id = MessageRequests.messageId(input.messageId);
                folderName = MessageRequests.requiredFolder(input.destinationFolder);
            } catch (IllegalArgumentException invalid) {
                return invalidInput(invalid);
            }
            OutlookMailClient.Session session = client.openSession(call);
            String messagePath = "/messages/" + id;
            GraphResponse read = readSelected(session, messagePath, "id,parentFolderId");
            if (read.outcome != GraphResponse.Outcome.SUCCESS) return terminal(call, id, read);
            try {
                MessageSummary message = MessageResults.summary(MessageResults.document(read.body));
                GraphResponse folder = readSelected(session, "/mailFolders/" + folderName, "id,displayName");
                if (folder.outcome == GraphResponse.Outcome.MISSING_ITEM)
                    return MutationAttempt.branch("providerRejected", EMPTY_MOVE, receipt(call, id, folder),
                            failure(FailureKind.NOT_FOUND, "The Outlook Mail destination folder does not exist"));
                if (folder.outcome != GraphResponse.Outcome.SUCCESS) return terminal(call, id, folder);
                JsonNode destination = MessageResults.document(folder.body);
                String folderId = MessageResults.text(destination.path("id"));
                if (!MessageRequests.isGraphId(folderId)) return invalidResponse();
                String displayName = MessageResults.text(destination.path("displayName"));
                if (folderId.equals(message.folderId)) {
                    return MutationAttempt.branch("moved", new MovedMessage(message.id, folderId, displayName, true),
                            receipt(call, message.id, read));
                }
                ObjectNode payload = MessageResults.JSON.createObjectNode().put("destinationId", folderId);
                GraphResponse moved = session.write("POST", messagePath + "/move", payload);
                if (moved.outcome == GraphResponse.Outcome.MISSING_ITEM)
                    return MutationAttempt.retry(failure(FailureKind.NOT_FOUND, "Outlook Mail message vanished during the move"));
                if (moved.outcome != GraphResponse.Outcome.SUCCESS) return terminal(call, id, moved);
                MessageSummary confirmed = MessageResults.summary(MessageResults.document(moved.body));
                return MutationAttempt.branch("moved", new MovedMessage(confirmed.id, folderId, displayName, false),
                        receipt(call, confirmed.id, moved));
            } catch (IOException malformed) {
                return invalidResponse();
            }
        }
    }

    private static final class SetFlags extends Update<SetMessageFlagsInput, MessageFlags> {
        SetFlags(OutlookMailClient client) { super(client, SET_FLAGS, EMPTY_FLAGS); }

        @Override public MutationAttempt<MessageFlags> invoke(Call call, SetMessageFlagsInput input)
                throws InterruptedException {
            String id;
            try {
                if (input == null) throw new IllegalArgumentException("Outlook Mail flag input is required");
                id = MessageRequests.messageId(input.messageId);
                validateFlags(input);
            } catch (IllegalArgumentException invalid) {
                return invalidInput(invalid);
            }
            OutlookMailClient.Session session = client.openSession(call);
            String path = "/messages/" + id;
            GraphResponse read = readSelected(session, path, "id,isRead,flag,categories");
            if (read.outcome != GraphResponse.Outcome.SUCCESS) return terminal(call, id, read);
            try {
                JsonNode document = MessageResults.document(read.body);
                MessageSummary current = MessageResults.summary(document);
                List<String> categories = current.categories;
                ObjectNode changes = MessageResults.JSON.createObjectNode();
                boolean isRead = input.isRead == null ? current.isRead : input.isRead;
                if (isRead != current.isRead) changes.put("isRead", isRead);
                String flag = input.flagStatus == null ? current.flagStatus : input.flagStatus;
                if (!flag.equals(current.flagStatus)) changes.putObject("flag").put("flagStatus", flag);
                if (input.categories != null && !sameCategories(input.categories, document.path("categories"))) {
                    categories = input.categories;
                    changes.set("categories", MessageResults.JSON.valueToTree(categories));
                }
                if (changes.isEmpty()) {
                    return MutationAttempt.branch("updated", new MessageFlags(current.id, isRead, flag, categories, true),
                            receipt(call, current.id, read));
                }
                GraphResponse updated = session.write("PATCH", path, changes);
                if (updated.outcome != GraphResponse.Outcome.SUCCESS) return terminal(call, current.id, updated);
                return MutationAttempt.branch("updated", new MessageFlags(current.id, isRead, flag, categories, false),
                        receipt(call, current.id, updated));
            } catch (IOException malformed) {
                return invalidResponse();
            }
        }
    }

    private static void validateFlags(SetMessageFlagsInput input) {
        if (input.isRead == null && input.flagStatus == null && input.categories == null)
            throw new IllegalArgumentException("Set at least one of isRead, flagStatus, and categories");
        if (input.flagStatus != null && !"notFlagged".equals(input.flagStatus)
                && !"flagged".equals(input.flagStatus) && !"complete".equals(input.flagStatus))
            throw new IllegalArgumentException("flagStatus must be notFlagged, flagged, or complete");
        if (input.categories == null) return;
        if (input.categories.size() > 25) throw new IllegalArgumentException("Outlook Mail allows up to 25 categories");
        Set<String> names = new HashSet<>();
        for (String name : input.categories) {
            if (name == null || name.isEmpty() || !MessageRequests.strip(name).equals(name)
                    || name.codePointCount(0, name.length()) > 255
                    || name.codePoints().anyMatch(character -> character < 32 || character == 127)
                    || !names.add(lowercase(name))) {
                throw new IllegalArgumentException("Categories must be distinct single-line names of at most 255 characters");
            }
        }
    }

    private static boolean sameCategories(List<String> requested, JsonNode raw) throws IOException {
        List<String> current = new ArrayList<>();
        for (JsonNode category : MessageResults.list(raw, false)) current.add(MessageResults.text(category));
        if (requested.size() != current.size()) return false;
        Set<String> names = new HashSet<>();
        for (String category : current) names.add(lowercase(category));
        return requested.stream().allMatch(category -> names.contains(lowercase(category)));
    }

    private static String lowercase(String value) {
        StringBuilder lowered = new StringBuilder(value.length());
        value.codePoints().map(Character::toLowerCase).forEach(lowered::appendCodePoint);
        return lowered.toString();
    }

    private static GraphResponse readSelected(OutlookMailClient.Session session, String path, String properties)
            throws InterruptedException {
        Map<String, String> query = Collections.singletonMap("$select", properties);
        return session.get(path, query, null, false);
    }

    static boolean isDefiniteRefusal(int status) {
        switch (status) {
            case 400: case 401: case 403: case 404: case 411:
            case 413: case 414: case 415: case 422: return true;
            default: return false;
        }
    }
}
