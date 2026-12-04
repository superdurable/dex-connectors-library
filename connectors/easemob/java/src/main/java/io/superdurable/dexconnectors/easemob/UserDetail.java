// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easemob;

import com.fasterxml.jackson.annotation.*;

/** UserDetail contains selected nonsecret Easemob account fields. */
public final class UserDetail {
    /** UserID is the registered IM user ID. */
    public final String userId;

    /** UserUUID is Easemob's internal identifier for this user. */
    public final String userUuid;

    /** CreatedAtMilliseconds is account creation time in Unix milliseconds. */
    public final long createdAtMilliseconds;

    /** ModifiedAtMilliseconds is the last account modification time in Unix milliseconds. */
    public final long modifiedAtMilliseconds;

    /** Activated reports whether the account can be used. */
    public final boolean activated;

    /** Nickname is the optional push notification nickname. */
    public final String nickname;

    /** Construct the typed UserDetail value. */
    @JsonCreator
    public UserDetail(
            @JsonProperty("userId") String userId,
            @JsonProperty("userUuid") String userUuid,
            @JsonProperty("createdAtMilliseconds") long createdAtMilliseconds,
            @JsonProperty("modifiedAtMilliseconds") long modifiedAtMilliseconds,
            @JsonProperty("activated") boolean activated,
            @JsonProperty("nickname") String nickname) {
        this.userId = userId == null ? "" : userId;
        this.userUuid = userUuid == null ? "" : userUuid;
        this.createdAtMilliseconds = createdAtMilliseconds;
        this.modifiedAtMilliseconds = modifiedAtMilliseconds;
        this.activated = activated;
        this.nickname = nickname == null ? "" : nickname;
    }
}
