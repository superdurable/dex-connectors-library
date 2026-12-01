// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gemini.GeminiSteps.GenerateContentResult;
import io.superdurable.dexconnectors.sdk.*;

/** Generate a one-sentence summary using the configured model. */
public final class GenerateSummaryFlow implements Flow<String> {
  private final QueryStep<
          String, GenerateContentRequest, GenerateContentResponse, GenerateContentResult>
      query;
  private final ReturnResult complete = new ReturnResult();

  /** Bind the Gemini generateContent Query when the example Worker starts. */
  public GenerateSummaryFlow(GeminiClient client) {
    // dex:group group-id:generation group-label:"Gemini"
    // dex:explanation text:"Generate a one-sentence summary using the configured model."
    query =
        new QueryStep<
            String, GenerateContentRequest, GenerateContentResponse, GenerateContentResult>(
            GeminiSteps.newGenerateContentStep(
                    "GenerateSummary",
                    String.class,
                    new StepAnnotations(
                        "generation",
                        "Gemini",
                        "Generate a one-sentence summary using the configured model."),
                    client.generateContent(),
                    new ConnectionRef("google", "gemini-api"),
                    input ->
                        new GenerateContentRequest(
                            "",
                            "Summarize the supplied text in one sentence.",
                            java.util.Collections.singletonList(
                                new Content(
                                    "user", java.util.Collections.singletonList(new Part(input)))),
                            "",
                            null,
                            null,
                            0,
                            null))
                .branch("generated", ReturnResult.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaGeminiGenerateSummary";
  }

  @Override
  public StepList<String> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:generation group-label:"Gemini"
  // dex:explanation text:"Return the visible text from the first candidate."
  public static final class ReturnResult implements Step<GenerateContentResult> {
    @Override
    public Class<GenerateContentResult> getInputType() {
      return GenerateContentResult.class;
    }

    @Override
    public StepDecision execute(Context context, GenerateContentResult result) {
      return StepDecision.gracefulComplete(result.getValue().text);
    }
  }
}
