// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Account credentials resolved before each tracking request. */
public final class Credentials {
    /**
     * KuaidiBird merchant ID (EBusinessID), a decimal identifier from https://www.kdniao.com > user
     * management console > 我的服务 (My Services) > 用户信息 (User Information).
     */
    public final SecretString businessId;

    /**
     * Secret AppKey/API key paired with the merchant ID from https://www.kdniao.com > user
     * management console > 我的服务 (My Services) > 用户信息 (User Information).
     */
    public final SecretString apiKey;

    /** Bind the paired credentials supplied by the provider. */
    public Credentials(SecretString businessId, SecretString apiKey) {
        this.businessId = businessId;
        this.apiKey = apiKey;
    }
}
