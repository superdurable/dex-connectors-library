// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.kingsoftoffice.FolderSteps.*;
import io.superdurable.dexconnectors.kingsoftoffice.ListFolderFilesFlow.ListFolderFilesRequest;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of file metadata. */
public final class ListFolderFilesFlow implements Flow<ListFolderFilesRequest> {
  /** Form input for this Wps Flow. */
  public static final class ListFolderFilesRequest {
    /** Continuation cursor. */
    public String pageToken;

    /** Selected drive ID. */
    public String driveId;

    /** Folder ID. Use 0 for the drive root. */
    public String parentId;
  }

  private final QueryStep<
          ListFolderFilesRequest,
          ListFolderFilesInput,
          ListFolderFilesOutput,
          ListFolderFilesResult>
      query;
  private final ReturnListFolderFilesOutput complete = new ReturnListFolderFilesOutput();

  /** Bind the Wps query when the Worker registers this Flow. */
  public ListFolderFilesFlow(Query<ListFolderFilesInput, ListFolderFilesOutput> operation) {
    query =
        new QueryStep<
            ListFolderFilesRequest,
            ListFolderFilesInput,
            ListFolderFilesOutput,
            ListFolderFilesResult>(
            FolderSteps.newListFolderFilesStep(
                    "ListFolderFiles",
                    ListFolderFilesRequest.class,
                    new StepAnnotations(
                        "files", "WPS folder contents", "List one page of file metadata."),
                    operation,
                    new ConnectionRef("kingsoftoffice", "kingsoftoffice"),
                    input ->
                        new ListFolderFilesInput(input.driveId, input.parentId, input.pageToken))
                .branch("listed", ReturnListFolderFilesOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaWpsListFolderFiles";
  }

  @Override
  public StepList<ListFolderFilesRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:files group-label:"WPS folder contents"
  // dex:explanation text:"Return the selected page of file metadata."
  public static final class ReturnListFolderFilesOutput implements Step<ListFolderFilesResult> {
    @Override
    public Class<ListFolderFilesResult> getInputType() {
      return ListFolderFilesResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListFolderFilesResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
