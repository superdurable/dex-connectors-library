// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Device contains non-secret device identity and online state. */
public final class Device {
    /** DeviceID is Aqara's stable device ID. */
    public final String deviceId;

    /** DeviceName is the user-assigned display name. */
    public final String deviceName;

    /** Model is Aqara's device model identifier. */
    public final String model;

    /** ModelType is 1 or 2 for a gateway and 3 for a child device. */
    public final long modelType;

    /** Online reports the documented state value 1. */
    public final boolean online;

    /** FirmwareVersion is the installed firmware version if reported. */
    public final String firmwareVersion;

    /** PositionID is the provider location ID if reported. */
    public final String positionId;

    /** ParentDeviceID is the gateway device ID for a child device. */
    public final String parentDeviceId;

    /** TimeZone is the device's reported timezone if available. */
    public final String timeZone;

    /** Construct a typed Device value. */
    @JsonCreator
    public Device(
            @JsonProperty("deviceId") String deviceId,
            @JsonProperty("deviceName") String deviceName,
            @JsonProperty("model") String model,
            @JsonProperty("modelType") long modelType,
            @JsonProperty("online") boolean online,
            @JsonProperty("firmwareVersion") String firmwareVersion,
            @JsonProperty("positionId") String positionId,
            @JsonProperty("parentDeviceId") String parentDeviceId,
            @JsonProperty("timeZone") String timeZone) {
        this.deviceId = (deviceId == null ? "" : deviceId);
        this.deviceName = (deviceName == null ? "" : deviceName);
        this.model = (model == null ? "" : model);
        this.modelType = modelType;
        this.online = online;
        this.firmwareVersion = (firmwareVersion == null ? "" : firmwareVersion);
        this.positionId = (positionId == null ? "" : positionId);
        this.parentDeviceId = (parentDeviceId == null ? "" : parentDeviceId);
        this.timeZone = (timeZone == null ? "" : timeZone);
    }
}
