// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.time.OffsetDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeFormatterBuilder;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import org.jsoup.nodes.Element;
import org.jsoup.nodes.Node;
import org.jsoup.nodes.TextNode;
import org.jsoup.parser.Parser;
import org.jsoup.select.NodeFilter;
import org.jsoup.select.NodeTraversor;

final class MessageResults {
    static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final DateTimeFormatter UTC_TIMESTAMP = new DateTimeFormatterBuilder().appendInstant(-1).toFormatter();
    private static final String ZERO_TIME = "0001-01-01T00:00:00Z";
    private static final int MAX_TEXT_BYTES = 64 << 10;
    private static final Set<String> BLOCKS = new HashSet<>(Arrays.asList(
            "br", "p", "div", "li", "tr", "h1", "h2", "h3", "h4", "blockquote"));

    private MessageResults() {}

    static SearchMessagesOutput page(String folder, byte[] body) throws IOException {
        JsonNode response = document(body);
        List<MessageSummary> messages = new ArrayList<>();
        for (JsonNode item : list(response.path("value"), true)) {
            if (messages.size() == 50) break;
            messages.add(summary(item));
        }
        String nextPage = text(response.path("@odata.nextLink"));
        if (!nextPage.isEmpty()) {
            try {
                MessageRequests.nextPage(nextPage);
            } catch (IllegalArgumentException invalidCursor) {
                throw malformedResponse();
            }
        }
        return new SearchMessagesOutput(folder, messages, !nextPage.isEmpty(), nextPage);
    }

    static Message message(byte[] body) throws IOException {
        JsonNode response = document(body);
        MessageSummary summary = summary(response);
        JsonNode bodyNode = optionalObject(response.path("body"));
        String content = text(bodyNode.path("content"));
        boolean isHtml = text(bodyNode.path("contentType")).equalsIgnoreCase("html");
        if (isHtml) content = htmlText(content);
        byte[] utf8 = content.getBytes(StandardCharsets.UTF_8);
        boolean truncated = utf8.length > MAX_TEXT_BYTES;
        if (truncated) {
            int end = MAX_TEXT_BYTES;
            while ((utf8[end] & 0xc0) == 0x80) end--;
            content = new String(utf8, 0, end, StandardCharsets.UTF_8);
        }
        return fullMessage(summary, addresses(response.path("bccRecipients")), content, truncated,
                isHtml ? "html" : "text", text(response.path("webLink")), Collections.emptyList(), false);
    }

    static Message withAttachments(Message message, byte[] body) throws IOException {
        JsonNode response = document(body);
        List<Attachment> values = new ArrayList<>();
        boolean more = !text(response.path("@odata.nextLink")).isEmpty();
        for (JsonNode item : list(response.path("value"), true)) {
            if (values.size() == 50) {
                more = true;
                break;
            }
            JsonNode attachment = optionalObject(item);
            String id = text(attachment.path("id"));
            JsonNode size = attachment.path("size");
            if (!isAbsent(size) && (!size.isIntegralNumber() || !size.canConvertToLong())) throw malformedResponse();
            long bytes = size.asLong(0);
            if (id.isEmpty() || bytes < 0) throw malformedResponse();
            values.add(new Attachment(id, text(attachment.path("name")), text(attachment.path("contentType")),
                    bytes, bool(attachment.path("isInline")), attachmentKind(text(attachment.path("@odata.type")))));
        }
        return fullMessage(message, message.bcc, message.text, message.isTextTruncated,
                message.textSource, message.webLink, values, more);
    }

    private static Message fullMessage(MessageSummary summary, List<EmailAddress> bcc, String text,
            boolean textIsTruncated, String source, String webLink, List<Attachment> attachments,
            boolean attachmentsAreTruncated) {
        return new Message(summary.id, summary.conversationId, summary.internetMessageId, summary.folderId,
                summary.subject, summary.from, summary.sender, summary.replyTo, summary.to, summary.cc,
                summary.receivedAt, summary.sentAt, summary.isRead, summary.isDraft, summary.flagStatus,
                summary.categories, summary.importance, summary.hasAttachments, summary.preview, bcc, text,
                textIsTruncated, source, webLink, attachments, attachmentsAreTruncated);
    }

    private static MessageSummary summary(JsonNode item) throws IOException {
        JsonNode message = optionalObject(item);
        String id = text(message.path("id"));
        if (!MessageRequests.isGraphId(id)) throw malformedResponse();
        boolean isDraft = bool(message.path("isDraft"));
        String receivedAt = timestamp(message.path("receivedDateTime"));
        String sentAt = timestamp(message.path("sentDateTime"));
        timestamp(message.path("createdDateTime"));
        String flag = text(optionalObject(message.path("flag")).path("flagStatus"));
        List<String> categories = new ArrayList<>();
        for (JsonNode value : list(message.path("categories"), false)) {
            String category = text(value);
            if (categories.size() < 25) categories.add(category);
        }
        return new MessageSummary(id, text(message.path("conversationId")), text(message.path("internetMessageId")),
                text(message.path("parentFolderId")), truncate(text(message.path("subject")), 255),
                address(message.path("from")), address(message.path("sender")), addresses(message.path("replyTo")),
                addresses(message.path("toRecipients")), addresses(message.path("ccRecipients")),
                receivedAt.isEmpty() ? ZERO_TIME : receivedAt, isDraft ? "" : sentAt, bool(message.path("isRead")),
                isDraft, flag.isEmpty() ? "notFlagged" : flag, categories, text(message.path("importance")),
                bool(message.path("hasAttachments")), truncate(text(message.path("bodyPreview")), 255));
    }

    private static String timestamp(JsonNode field) throws IOException {
        String raw = text(field);
        if (isAbsent(field)) return "";
        try {
            return UTC_TIMESTAMP.format(OffsetDateTime.parse(raw).toInstant());
        } catch (DateTimeException invalidTimestamp) {
            throw malformedResponse();
        }
    }

    private static List<EmailAddress> addresses(JsonNode entries) throws IOException {
        List<EmailAddress> result = new ArrayList<>();
        for (JsonNode entry : list(entries, false)) {
            EmailAddress recipient = address(entry);
            if (recipient != null && result.size() < 50) result.add(recipient);
        }
        return result;
    }

    private static EmailAddress address(JsonNode entry) throws IOException {
        JsonNode address = optionalObject(optionalObject(entry).path("emailAddress"));
        String value = text(address.path("address"));
        String name = text(address.path("name"));
        return value.isEmpty() ? null : new EmailAddress(name, value);
    }

    private static String htmlText(String html) {
        StringBuilder text = new StringBuilder();
        NodeTraversor.filter(new NodeFilter() {
            @Override
            public FilterResult head(Node node, int depth) {
                if (node instanceof TextNode) text.append(((TextNode) node).getWholeText());
                if (node instanceof Element) {
                    String tag = ((Element) node).normalName().toLowerCase(Locale.ROOT);
                    if ("script".equals(tag) || "style".equals(tag) || "head".equals(tag)) {
                        return FilterResult.SKIP_ENTIRELY;
                    }
                    // Go's text extractor ignores self-closing start tags.
                    int end = node.sourceRange().end().pos();
                    if (BLOCKS.contains(tag) && end >= 2 && html.charAt(end - 2) != '/') text.append('\n');
                }
                return FilterResult.CONTINUE;
            }

            @Override
            public FilterResult tail(Node node, int depth) {
                return FilterResult.CONTINUE;
            }
        }, Parser.htmlParser().setTrackPosition(true).parseInput(html, ""));
        return MessageRequests.strip(text.toString());
    }

    private static String attachmentKind(String odataType) {
        switch (odataType) {
            case "#microsoft.graph.itemAttachment": return "item";
            case "#microsoft.graph.referenceAttachment": return "reference";
            default: return "file";
        }
    }

    private static String truncate(String value, int maximum) {
        return value.substring(0, value.offsetByCodePoints(0, Math.min(value.codePointCount(0, value.length()), maximum)));
    }

    private static JsonNode document(byte[] body) throws IOException {
        JsonNode document = JSON.readTree(body);
        if (document == null || !document.isObject()) throw malformedResponse();
        return document;
    }

    private static JsonNode optionalObject(JsonNode value) throws IOException {
        if (!isAbsent(value) && !value.isObject()) throw malformedResponse();
        return value;
    }

    private static Iterable<JsonNode> list(JsonNode value, boolean required) throws IOException {
        if (value.isArray()) return value;
        if (!required && isAbsent(value)) return Collections.emptyList();
        throw malformedResponse();
    }

    private static String text(JsonNode value) throws IOException {
        if (isAbsent(value)) return "";
        if (!value.isTextual()) throw malformedResponse();
        return value.textValue();
    }

    private static boolean bool(JsonNode value) throws IOException {
        if (isAbsent(value)) return false;
        if (!value.isBoolean()) throw malformedResponse();
        return value.booleanValue();
    }

    private static boolean isAbsent(JsonNode value) {
        return value.isMissingNode() || value.isNull();
    }

    private static IOException malformedResponse() {
        return new IOException("Microsoft Graph returned an invalid message or attachment response");
    }

    static <T> List<T> immutableList(List<T> list) {
        return list == null ? null : Collections.unmodifiableList(new ArrayList<>(list));
    }
}
