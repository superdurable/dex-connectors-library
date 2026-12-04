// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Credentials resolved for one authorized waybill request. */
public final class Credentials {
    /**
     * Application AppKey from https://open.jdl.com under 控制台 > 开发管理 > 应用管理 > 概览 after creating a
     * merchant application.
     */
    public final String appKey;

    /** Application AppSecret from https://open.jdl.com under 控制台 > 开发管理 > 应用管理 > 概览. */
    public final SecretString appSecret;

    /**
     * Access token shown by https://oauth.jdl.com/oauth/authorize in 授权介绍 > 简化模式 after the JD
     * Logistics enabled merchant account authorizes the application.
     */
    public final SecretString accessToken;

    /**
     * Merchant customer code issued by JD Logistics sales after signing, then shown at
     * https://open.jdl.com under 控制台 > 个人中心 > 资质管理.
     */
    public final String customerCode;

    /** Bind the credential fields supplied by the provider account. */
    public Credentials(
            String appKey, SecretString appSecret, SecretString accessToken, String customerCode) {
        this.appKey = appKey;
        this.appSecret = appSecret;
        this.accessToken = accessToken;
        this.customerCode = customerCode;
    }
}
