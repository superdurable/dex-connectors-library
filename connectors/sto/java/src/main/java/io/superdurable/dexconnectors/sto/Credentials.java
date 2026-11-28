// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Credentials resolved for one authorized waybill request. */
public final class Credentials {
    /** Subscription application's App Key from https://open.sto.cn under 控制台 > 应用管理 > 应用详情. */
    public final String appKey;

    /**
     * Secret paired with the subscription App Key at https://open.sto.cn under 控制台 > 应用管理 > 应用详情.
     */
    public final SecretString appSecret;

    /**
     * Subscription application's resource code (from_code) from https://open.sto.cn under 控制台 >
     * 应用管理 > 应用详情.
     */
    public final String fromCode;

    /** Bind the credential fields supplied by the provider account. */
    public Credentials(String appKey, SecretString appSecret, String fromCode) {
        this.appKey = appKey;
        this.appSecret = appSecret;
        this.fromCode = fromCode;
    }
}
