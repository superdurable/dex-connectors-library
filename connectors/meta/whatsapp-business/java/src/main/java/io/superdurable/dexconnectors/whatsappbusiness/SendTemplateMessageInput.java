// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.*;

import java.util.*;

/** Input for sending a WhatsApp template message. */
public final class SendTemplateMessageInput extends MessageInput {
    /** Numeric registered sender ID. */
    public final String phoneNumberId;

    /** International recipient number without a leading plus. */
    public final String recipient;

    /** Approved template name. */
    public final String templateName;

    /** Approved locale such as en_US. */
    public final String languageCode;

    /** Text substitutions in body placeholder order. */
    public final List<String> bodyParameters;

    /** Construct one template message. */
    @JsonCreator
    public SendTemplateMessageInput(
            @JsonProperty("phoneNumberId") String phoneNumberId,
            @JsonProperty("recipient") String recipient,
            @JsonProperty("templateName") String templateName,
            @JsonProperty("languageCode") String languageCode,
            @JsonProperty("bodyParameters") List<String> bodyParameters) {
        this.phoneNumberId = phoneNumberId == null ? "" : phoneNumberId;
        this.recipient = recipient == null ? "" : recipient;
        this.templateName = templateName == null ? "" : templateName;
        this.languageCode = languageCode == null ? "" : languageCode;
        this.bodyParameters =
                bodyParameters == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(bodyParameters));
    }

    String sender() {
        return phoneNumberId;
    }

    ObjectNode payload() {
        if (!validAddress(phoneNumberId, recipient)) return null;
        if (!templateName.matches("[a-z0-9_]{1,512}")
                || !languageCode.matches("[a-z]{2,3}(?:_[A-Z]{2})?")
                || bodyParameters.size() > 50) return null;
        ObjectNode body = envelope(recipient, "template");
        ObjectNode template = body.putObject("template").put("name", templateName);
        template.putObject("language").put("code", languageCode);
        if (!bodyParameters.isEmpty()) {
            ArrayNode parameters =
                    template.putArray("components")
                            .addObject()
                            .put("type", "body")
                            .putArray("parameters");
            for (String p : bodyParameters) {
                if (!bounded(p, 1024)) return null;
                parameters.addObject().put("type", "text").put("text", p);
            }
        }
        return body;
    }
}
