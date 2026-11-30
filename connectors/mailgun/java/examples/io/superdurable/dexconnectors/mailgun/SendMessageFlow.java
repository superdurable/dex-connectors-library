// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mailgun.MailgunSteps.*;
import io.superdurable.dexconnectors.mailgun.SendMessageFlow.MessageRequest;
import io.superdurable.dexconnectors.sdk.*;

import java.util.List;
import java.util.stream.Collectors;

/** Queue one message through a verified domain. */
public final class SendMessageFlow implements Flow<MessageRequest> {
    /** Fields entered when starting this Mailgun Flow. */
    public static final class MessageRequest {
        /** Verified sending domain. */
        public String domainName;

        /** Authorized sender address. */
        public String from;

        /** One to 1000 primary recipients. */
        public List<String> to;

        /** Optional visible copy recipients. */
        public List<String> cc;

        /** Optional blind copy recipients. */
        public List<String> bcc;

        /** Optional reply address. */
        public String replyTo;

        /** Message subject up to 998 UTF-8 bytes. */
        public String subject;

        /** Plain text body. Supply text or HTML. */
        public String text;

        /** HTML body. */
        public String html;

        /** Optional analytics tags. */
        public List<String> tags;

        /** Optional additional email headers. */
        public List<HeaderEntry> customHeaders;

        private SendMessageInput toSendMessage() {
            List<MessageHeader> headers =
                    customHeaders == null
                            ? null
                            : customHeaders.stream()
                                    .map(
                                            header ->
                                                    header == null
                                                            ? null
                                                            : new MessageHeader(
                                                                    header.name, header.value))
                                    .collect(Collectors.toList());
            return new SendMessageInput(
                    domainName, from, to, cc, bcc, replyTo, subject, text, html, tags, headers);
        }
    }

    /** A custom header on the outgoing email. */
    public static final class HeaderEntry {
        /** Mail header name without its provider prefix. */
        public String name;

        /** Header value without line breaks. */
        public String value;
    }

    private final MutationStep<MessageRequest, SendMessageInput, SentMessage, SendMessageResult>
            write;
    private final ReturnSentMessage complete = new ReturnSentMessage();

    /** Bind the Mailgun operation when the Worker registers this Flow. */
    public SendMessageFlow(Mutation<SendMessageInput, SentMessage> operation) {
        write =
                new MutationStep<MessageRequest, SendMessageInput, SentMessage, SendMessageResult>(
                        MailgunSteps.newSendMessageStep(
                                        "SendMessage",
                                        MessageRequest.class,
                                        new StepAnnotations(
                                                "mailgun",
                                                "Mailgun",
                                                "Queue one message through a verified domain."),
                                        operation,
                                        new ConnectionRef("mailgun", "mailgun"),
                                        MessageRequest::toSendMessage)
                                .branch("sent", ReturnSentMessage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMailgunSendMessage";
    }

    @Override
    public StepList<MessageRequest> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:mailgun group-label:"Mailgun"
    // dex:explanation text:"Return the selected Mailgun result."
    public static final class ReturnSentMessage implements Step<SendMessageResult> {
        @Override
        public Class<SendMessageResult> getInputType() {
            return SendMessageResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendMessageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
