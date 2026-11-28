// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zto;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Credentials resolved for one authorized waybill request. */
public final class Credentials {
    /** Application AppKey from https://open.zto.com under 控制台 > 业务对接 > 开发者对接 > 应用详情 > 应用信息. */
    public final String appKey;

    /** Secret paired with AppKey at https://open.zto.com under 控制台 > 业务对接 > 开发者对接 > 应用详情 > 应用信息. */
    public final SecretString appSecret;

    /** Bind the credential fields supplied by the provider account. */
    public Credentials(String appKey, SecretString appSecret) {
        this.appKey = appKey;
        this.appSecret = appSecret;
    }
}
