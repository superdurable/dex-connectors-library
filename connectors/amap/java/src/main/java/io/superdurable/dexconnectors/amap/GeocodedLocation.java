// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amap;

import com.fasterxml.jackson.annotation.*;

/** One location candidate in Amap provider order. */
public final class GeocodedLocation {
    /** Complete address returned by Amap. */
    public final String formattedAddress;

    /** Province or direct-administered municipality. */
    public final String province;

    /** City when supplied as text. */
    public final String city;

    /** District when supplied as text. */
    public final String district;

    /** Administrative division code. */
    public final String adcode;

    /** East-west coordinate in degrees. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize(using = CoordinateSerializer.class)
    public final double longitude;

    /** North-south coordinate in degrees. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize(using = CoordinateSerializer.class)
    public final double latitude;

    /** Provider match-precision label. */
    public final String level;

    /** Construct the GeocodedLocation wire value. */
    @JsonCreator
    public GeocodedLocation(
            @JsonProperty("formattedAddress") String formattedAddress,
            @JsonProperty("province") String province,
            @JsonProperty("city") String city,
            @JsonProperty("district") String district,
            @JsonProperty("adcode") String adcode,
            @JsonProperty("longitude") double longitude,
            @JsonProperty("latitude") double latitude,
            @JsonProperty("level") String level) {
        this.formattedAddress = formattedAddress == null ? "" : formattedAddress;
        this.province = province == null ? "" : province;
        this.city = city == null ? "" : city;
        this.district = district == null ? "" : district;
        this.adcode = adcode == null ? "" : adcode;
        this.longitude = longitude;
        this.latitude = latitude;
        this.level = level == null ? "" : level;
    }
}
