// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Tuya. */
public final class DeviceSteps {
  private DeviceSteps() {}

  /** Concrete Dex Step input for a GetDeviceDetails result. */
  public static final class GetDeviceDetailsResult extends QueryResult<DeviceDetail> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetDeviceDetailsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") DeviceDetail value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetDeviceDetails query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetDeviceDetailsInput, DeviceDetail, GetDeviceDetailsResult>
          newGetDeviceDetailsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetDeviceDetailsInput, DeviceDetail> operation,
              ConnectionRef connection,
              Function<I, GetDeviceDetailsInput> mapInput) {
    if (!"tuya".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Tuya connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        GetDeviceDetailsResult::new);
  }
}
