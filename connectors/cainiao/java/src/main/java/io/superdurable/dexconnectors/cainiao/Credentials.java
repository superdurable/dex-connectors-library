// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Credentials resolved for one authorized waybill request. */
public final class Credentials {
    /** TOP application AppKey from https://developer.alibaba.com under 控制台 > 开发 > 我的应用 > 应用管理. */
    public final String appKey;

    /**
     * Secret paired with AppKey at https://developer.alibaba.com under 控制台 > 开发 > 我的应用 > 应用管理 >
     * 应用信息.
     */
    public final SecretString appSecret;

    /**
     * Authorized merchant SessionKey (access token) from https://developer.alibaba.com under 控制台 >
     * 开发 > 我的应用 > 授权工具 after the merchant authorizes this application for the electronic-waybill
     * API.
     */
    public final SecretString sessionKey;

    /** Bind the credential fields supplied by the provider account. */
    public Credentials(String appKey, SecretString appSecret, SecretString sessionKey) {
        this.appKey = appKey;
        this.appSecret = appSecret;
        this.sessionKey = sessionKey;
    }
}
