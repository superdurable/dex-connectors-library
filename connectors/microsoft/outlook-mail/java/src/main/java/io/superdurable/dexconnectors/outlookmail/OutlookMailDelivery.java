// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;

final class OutlookMailDelivery {
    private static final String SEND = "sendMessage";
    private static final String REPLY = "replyToMessage";

    private OutlookMailDelivery() {}

    static Mutation<SendMessageInput, SentMessage> send(OutlookMailClient client) {
        return new SendMessage(client);
    }

    static Mutation<ReplyToMessageInput, SentMessage> reply(OutlookMailClient client) {
        return new ReplyToMessage(client);
    }

    private static final class SendMessage implements Mutation<SendMessageInput, SentMessage> {
        private final OutlookMailClient client;
        private final MutationDefinition definition = OutlookMailClient.mutationDefinition(SEND);

        private SendMessage(OutlookMailClient client) { this.client = client; }

        @Override public MutationDefinition definition() { return definition; }
        @Override public String idempotencyKey(CallId id, SendMessageInput input) { return id.value(); }

        @Override public MutationAttempt<SentMessage> invoke(Call call, SendMessageInput input) throws InterruptedException {
            try {
                DraftMessages.validate(input);
            } catch (IllegalArgumentException malformed) {
                return invalid(SEND, malformed);
            }
            return DraftDelivery.send(call, client, SEND, "/messages", marker -> DraftMessages.createMessage(input, marker), true);
        }
    }

    private static final class ReplyToMessage implements Mutation<ReplyToMessageInput, SentMessage> {
        private final OutlookMailClient client;
        private final MutationDefinition definition = OutlookMailClient.mutationDefinition(REPLY);

        private ReplyToMessage(OutlookMailClient client) { this.client = client; }

        @Override public MutationDefinition definition() { return definition; }
        @Override public String idempotencyKey(CallId id, ReplyToMessageInput input) { return id.value(); }

        @Override public MutationAttempt<SentMessage> invoke(Call call, ReplyToMessageInput input) throws InterruptedException {
            String replyPath;
            try {
                if (input == null) throw new IllegalArgumentException("Outlook Mail reply input is required");
                String id = MessageRequests.messageId(input.messageId);
                DraftMessages.validateText(input.text);
                replyPath = "/messages/" + id + (input.isReplyAll ? "/createReplyAll" : "/createReply");
            } catch (IllegalArgumentException malformed) {
                return invalid(REPLY, malformed);
            }
            return DraftDelivery.send(call, client, REPLY, replyPath,
                    marker -> MessageResults.JSON.createObjectNode().put("comment", input.text), false);
        }
    }

    private static MutationAttempt<SentMessage> invalid(String operation, IllegalArgumentException problem) {
        return MutationAttempt.branch("defect", DraftDelivery.pending("", ""), Receipt.empty(),
                DraftDelivery.failure(operation, FailureKind.VALIDATION, problem.getMessage()));
    }
}
