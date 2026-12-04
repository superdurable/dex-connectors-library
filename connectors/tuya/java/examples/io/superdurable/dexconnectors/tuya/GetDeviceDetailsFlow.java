// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tuya.DeviceSteps.*;

/** Read a linked device by ID. */
public final class GetDeviceDetailsFlow implements Flow<GetDeviceDetailsInput> {
  private final QueryStep<
          GetDeviceDetailsInput, GetDeviceDetailsInput, DeviceDetail, GetDeviceDetailsResult>
      query;
  private final ReturnDeviceDetail complete = new ReturnDeviceDetail();

  /** Bind the Tuya query when the Worker registers this Flow. */
  public GetDeviceDetailsFlow(Query<GetDeviceDetailsInput, DeviceDetail> operation) {
    query =
        new QueryStep<
            GetDeviceDetailsInput, GetDeviceDetailsInput, DeviceDetail, GetDeviceDetailsResult>(
            DeviceSteps.newGetDeviceDetailsStep(
                    "GetDeviceDetails",
                    GetDeviceDetailsInput.class,
                    new StepAnnotations("devices", "Tuya devices", "Read a linked device by ID."),
                    operation,
                    new ConnectionRef("tuya", "tuya"),
                    input -> input)
                .branch("found", ReturnDeviceDetail.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTuyaGetDeviceDetails";
  }

  @Override
  public StepList<GetDeviceDetailsInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:devices group-label:"Tuya devices"
  // dex:explanation text:"Return the device metadata."
  public static final class ReturnDeviceDetail implements Step<GetDeviceDetailsResult> {
    @Override
    public Class<GetDeviceDetailsResult> getInputType() {
      return GetDeviceDetailsResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetDeviceDetailsResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
