// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.onenet.DeviceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the named device in the configured product. */
public final class QueryDeviceDetailFlow implements Flow<QueryDeviceDetailInput> {
  private final QueryStep<
          QueryDeviceDetailInput, QueryDeviceDetailInput, DeviceDetail, QueryDeviceDetailResult>
      query;
  private final ReturnDeviceDetail complete = new ReturnDeviceDetail();

  /** Bind the OneNet query when the Worker registers this Flow. */
  public QueryDeviceDetailFlow(Query<QueryDeviceDetailInput, DeviceDetail> operation) {
    query =
        new QueryStep<
            QueryDeviceDetailInput, QueryDeviceDetailInput, DeviceDetail, QueryDeviceDetailResult>(
            DeviceSteps.newQueryDeviceDetailStep(
                    "QueryDeviceDetail",
                    QueryDeviceDetailInput.class,
                    new StepAnnotations(
                        "devices",
                        "OneNET devices",
                        "Read the named device in the configured product."),
                    operation,
                    new ConnectionRef("onenet", "onenet"),
                    input -> input)
                .branch("found", ReturnDeviceDetail.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaOneNetQueryDeviceDetail";
  }

  @Override
  public StepList<QueryDeviceDetailInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:devices group-label:"OneNET devices"
  // dex:explanation text:"Return the device metadata."
  public static final class ReturnDeviceDetail implements Step<QueryDeviceDetailResult> {
    @Override
    public Class<QueryDeviceDetailResult> getInputType() {
      return QueryDeviceDetailResult.class;
    }

    @Override
    public StepDecision execute(Context context, QueryDeviceDetailResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
