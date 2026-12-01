// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.nio.charset.StandardCharsets;
import java.util.*;

/** One text or markdown post to the group that owns the named connection. */
public final class SendGroupRobotMessageInput {
    /** Message format, either text or markdown. */
    public final String messageType;

    /** Nonempty UTF-8 content. Text permits 2048 bytes and markdown permits 4096. */
    public final String content;

    /** Member IDs to mention in a text post, including the special value @all. */
    public final List<String> mentionedUserIds;

    /** Mobile numbers to mention in a text post, including the special value @all. */
    public final List<String> mentionedMobileNumbers;

    /** Create a group robot post. Null mention lists are empty. */
    @JsonCreator
    public SendGroupRobotMessageInput(
            @JsonProperty("messageType") String messageType,
            @JsonProperty("content") String content,
            @JsonProperty("mentionedUserIds") List<String> users,
            @JsonProperty("mentionedMobileNumbers") List<String> mobiles) {
        this.messageType = messageType == null ? "" : messageType;
        this.content = content == null ? "" : content;
        this.mentionedUserIds = users == null ? Collections.emptyList() : users;
        this.mentionedMobileNumbers = mobiles == null ? Collections.emptyList() : mobiles;
    }

    boolean valid() {
        boolean text = "text".equals(messageType);
        if (!text && !"markdown".equals(messageType)
                || content.isEmpty()
                || content.length() > (text ? 2048 : 4096)
                || !StandardCharsets.UTF_8.newEncoder().canEncode(content)
                || size() > (text ? 2048 : 4096)) return false;
        if (!text && (!mentionedUserIds.isEmpty() || !mentionedMobileNumbers.isEmpty()))
            return false;
        return mentionedUserIds.stream().allMatch(SendGroupRobotMessageInput::validMention)
                && mentionedMobileNumbers.stream()
                        .allMatch(SendGroupRobotMessageInput::validMention);
    }

    private static boolean validMention(String value) {
        return value != null
                && !value.isEmpty()
                && value.length() <= 64
                && value.chars().allMatch(c -> c >= 33 && c <= 126 && c != '|');
    }

    int size() {
        return content.getBytes(StandardCharsets.UTF_8).length;
    }

    ObjectNode body() {
        ObjectNode root = WeComClient.JSON.createObjectNode().put("msgtype", messageType);
        ObjectNode message = root.putObject(messageType).put("content", content);
        if (!mentionedUserIds.isEmpty())
            message.set("mentioned_list", WeComClient.JSON.valueToTree(mentionedUserIds));
        if (!mentionedMobileNumbers.isEmpty())
            message.set(
                    "mentioned_mobile_list", WeComClient.JSON.valueToTree(mentionedMobileNumbers));
        return root;
    }
}
