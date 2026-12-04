// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Message inputs and delivery acknowledgements for provider-keyed email sends. */
public final class EmailDeliveryModels {
    private EmailDeliveryModels() {}

    /** One HTML message sent from a verified sender. */
    public static final class SendEmailInput {
        /** Verified sender address. */
        public final String from;

        /** Recipient addresses in provider order. */
        public final List<String> to;

        /** Message subject. */
        public final String subject;

        /** HTML message body. */
        public final String html;

        /** Construct a message accepted by the single or batch endpoint. */
        @JsonCreator
        public SendEmailInput(
                @JsonProperty("from") String from,
                @JsonProperty("to") List<String> to,
                @JsonProperty("subject") String subject,
                @JsonProperty("html") String html) {
            this.from = from;
            this.to = to;
            this.subject = subject;
            this.html = html;
        }

        boolean valid(boolean batch) {
            if (to == null || to.isEmpty() || (batch && to.size() > 50)) return false;
            if (missing(from, batch) || missing(subject, batch) || missing(html, batch))
                return false;
            for (String recipient : to) if (missing(recipient, batch)) return false;
            return true;
        }

        private static boolean missing(String value, boolean batch) {
            return value == null || (batch ? ResendClient.isBlank(value) : value.isEmpty());
        }
    }

    /** Up to 100 messages submitted under the same provider key. */
    public static final class SendBatchEmailsInput {
        /** Messages in delivery order. */
        public final List<SendEmailInput> emails;

        /** Construct an ordered delivery batch. */
        @JsonCreator
        public SendBatchEmailsInput(@JsonProperty("emails") List<SendEmailInput> emails) {
            this.emails = emails;
        }

        boolean valid() {
            if (emails == null || emails.isEmpty() || emails.size() > 100) return false;
            for (SendEmailInput email : emails)
                if (email == null || !email.valid(true)) return false;
            return true;
        }
    }

    /** Provider acknowledgement for one message. */
    public static final class SentEmail {
        /** Resend email identifier. */
        public final String id;

        /** Restore the acknowledged identifier. */
        @JsonCreator
        public SentEmail(@JsonProperty("id") String id) {
            this.id = id;
        }
    }

    /** Provider acknowledgements ordered like the submitted messages. */
    public static final class SentEmailPage {
        /** Each message's acknowledged identifier, empty for an unsuccessful send. */
        public final List<SentEmail> data;

        /** Restore the batch acknowledgements. */
        @JsonCreator
        public SentEmailPage(@JsonProperty("data") List<SentEmail> data) {
            this.data = data;
        }
    }
}
