// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;

import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

/** One text or markdown message addressed to the self-built application's visible members. */
public final class SendApplicationMessageInput {
    private static final Pattern GROUP = Pattern.compile("[1-9][0-9]{0,9}");

    /** Address the whole visible membership. Exclusive with the recipient lists. */
    public final boolean toAllMembers;

    /** Up to 1000 visible member IDs. */
    public final List<String> toUserIds;

    /** Up to 100 positive decimal department IDs. */
    public final List<String> toDepartmentIds;

    /** Up to 100 positive decimal tag IDs. */
    public final List<String> toTagIds;

    /** Either text or markdown. */
    public final String messageType;

    /** Nonempty UTF-8 content of at most 2048 bytes. */
    public final String content;

    /** Apply WeCom's forwarding restriction and watermark to a text message. */
    public final boolean isConfidential;

    /** Select either every visible member or explicit recipients. Null lists are empty. */
    @JsonCreator
    public SendApplicationMessageInput(
            @JsonProperty("toAllMembers") boolean all,
            @JsonProperty("toUserIds") List<String> users,
            @JsonProperty("toDepartmentIds") List<String> departments,
            @JsonProperty("toTagIds") List<String> tags,
            @JsonProperty("messageType") String type,
            @JsonProperty("content") String content,
            @JsonProperty("isConfidential") boolean confidential) {
        toAllMembers = all;
        toUserIds = users == null ? Collections.emptyList() : users;
        toDepartmentIds = departments == null ? Collections.emptyList() : departments;
        toTagIds = tags == null ? Collections.emptyList() : tags;
        messageType = type == null ? "" : type;
        this.content = content == null ? "" : content;
        isConfidential = confidential;
    }

    boolean valid() {
        if (content.isEmpty()
                || content.length() > 2048
                || !StandardCharsets.UTF_8.newEncoder().canEncode(content)
                || content.getBytes(StandardCharsets.UTF_8).length > 2048) return false;
        if (!"text".equals(messageType) && (!"markdown".equals(messageType) || isConfidential))
            return false;
        if (toAllMembers != (toUserIds.isEmpty() && toDepartmentIds.isEmpty() && toTagIds.isEmpty())
                || toUserIds.size() > 1000
                || toDepartmentIds.size() > 100
                || toTagIds.size() > 100) return false;
        return toUserIds.stream()
                        .allMatch(
                                s ->
                                        s != null
                                                && !s.isEmpty()
                                                && s.length() <= 64
                                                && !"@all".equals(s)
                                                && s.chars()
                                                        .allMatch(
                                                                c ->
                                                                        c >= 33 && c <= 126
                                                                                && c != '|'))
                && toDepartmentIds.stream().allMatch(SendApplicationMessageInput::group)
                && toTagIds.stream().allMatch(SendApplicationMessageInput::group);
    }

    private static boolean group(String value) {
        return value != null && GROUP.matcher(value).matches();
    }

    byte[] body(long agent) {
        ObjectNode out = WeComClient.JSON.createObjectNode();
        if (toAllMembers) out.put("touser", "@all");
        else if (!toUserIds.isEmpty()) out.put("touser", String.join("|", toUserIds));
        if (!toDepartmentIds.isEmpty()) out.put("toparty", String.join("|", toDepartmentIds));
        if (!toTagIds.isEmpty()) out.put("totag", String.join("|", toTagIds));
        out.put("msgtype", messageType)
                .put("agentid", agent)
                .putObject(messageType)
                .put("content", content);
        if (isConfidential) out.put("safe", 1);
        out.put("enable_duplicate_check", 1).put("duplicate_check_interval", 14400);
        return GoCompatibleJson.encode(out);
    }
}
