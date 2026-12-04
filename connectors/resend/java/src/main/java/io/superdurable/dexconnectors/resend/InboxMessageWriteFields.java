// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.isBlank;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.resend.InboxMessageWriteModels.*;

import java.util.List;

final class InboxMessageWriteFields {
    private InboxMessageWriteFields() {}

    private static ObjectNode message(
            String subject, String text, String html, List<String> cc, List<String> bcc) {
        ObjectNode fields = ResendClient.JSON.createObjectNode();
        if (!subject.isEmpty()) fields.put("subject", subject);
        if (!text.isEmpty()) fields.put("text", text);
        if (!html.isEmpty()) fields.put("html", html);
        if (!cc.isEmpty()) fields.set("cc", ResendClient.JSON.valueToTree(cc));
        if (!bcc.isEmpty()) fields.set("bcc", ResendClient.JSON.valueToTree(bcc));
        return fields;
    }

    static ObjectNode reply(ReplyInboxThreadEmailInput input) {
        if (isBlank(input.html) && isBlank(input.text))
            throw new IllegalArgumentException("reply requires HTML or text");
        ObjectNode fields = message(input.subject, input.text, input.html, input.cc, input.bcc);
        if (input.replyAll) fields.put("reply_all", true);
        return fields;
    }

    static ObjectNode forward(ForwardInboxThreadEmailInput input) {
        if (input.to.isEmpty() || input.to.stream().anyMatch(ResendClient::isBlank))
            throw new IllegalArgumentException("forward requires recipients");
        ObjectNode fields = message(input.subject, input.text, input.html, input.cc, input.bcc);
        fields.set("to", ResendClient.JSON.valueToTree(input.to));
        return fields;
    }

    static ObjectNode draft(CreateInboxDraftInput input) {
        long recipients = (long) input.to.size() + input.cc.size() + input.bcc.size();
        if (input.threadId.isEmpty() != input.replyToEmailId.isEmpty()
                || recipients > 50
                || java.util.stream.Stream.of(input.to, input.cc, input.bcc)
                        .flatMap(List::stream)
                        .anyMatch(ResendClient::isBlank)
                || (recipients == 0
                        && isBlank(input.text)
                        && isBlank(input.html)
                        && isBlank(input.subject)))
            throw new IllegalArgumentException("invalid draft content");
        ObjectNode fields = message(input.subject, input.text, input.html, input.cc, input.bcc);
        if (!input.to.isEmpty()) fields.set("to", ResendClient.JSON.valueToTree(input.to));
        if (!input.threadId.isEmpty()) {
            fields.put("thread_id", input.threadId);
            fields.put("reply_to_email_id", input.replyToEmailId);
        }
        return fields;
    }
}
