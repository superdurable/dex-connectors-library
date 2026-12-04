// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.kingsoftcloud.ListUsersFlow.ListUsersRequest;
import io.superdurable.dexconnectors.kingsoftcloud.UserSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of IAM user identities. */
public final class ListUsersFlow implements Flow<ListUsersRequest> {
  /** Form input for this KingsoftCloud Flow. */
  public static final class ListUsersRequest {
    /** Continuation marker from a previous page. */
    public String marker;

    /** Requested page size. */
    public long maxItems;
  }

  private final QueryStep<ListUsersRequest, ListUsersInput, ListUsersOutput, ListUsersResult> query;
  private final ReturnListUsersOutput complete = new ReturnListUsersOutput();

  /** Bind the KingsoftCloud query when the Worker registers this Flow. */
  public ListUsersFlow(Query<ListUsersInput, ListUsersOutput> operation) {
    query =
        new QueryStep<ListUsersRequest, ListUsersInput, ListUsersOutput, ListUsersResult>(
            UserSteps.newListUsersStep(
                    "ListUsers",
                    ListUsersRequest.class,
                    new StepAnnotations(
                        "users", "KingsoftCloud users", "List one page of IAM user identities."),
                    operation,
                    new ConnectionRef("kingsoftcloud", "kingsoftcloud"),
                    input -> new ListUsersInput(input.marker, input.maxItems))
                .branch("listed", ReturnListUsersOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaKingsoftCloudListUsers";
  }

  @Override
  public StepList<ListUsersRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:users group-label:"KingsoftCloud users"
  // dex:explanation text:"Return the selected page of IAM user identities."
  public static final class ReturnListUsersOutput implements Step<ListUsersResult> {
    @Override
    public Class<ListUsersResult> getInputType() {
      return ListUsersResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListUsersResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
