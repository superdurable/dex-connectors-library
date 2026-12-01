// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package llm

import (
	"encoding/json"
	"errors"
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo/textgen"
	"os"
	"testing"
)

func TestGeminiPortResponseConformance(t *testing.T) {
	const path = "testdata/gemini.json"
	raw, err := os.ReadFile(path)
	require.NoError(t, err)
	var fixture struct {
		Requests  json.RawMessage `json:"requests"`
		Responses []struct {
			Body     json.RawMessage `json:"body"`
			Expected json.RawMessage `json:"expected"`
		} `json:"responses"`
	}
	require.NoError(t, json.Unmarshal(raw, &fixture))
	require.NotEmpty(t, fixture.Responses)
	for _, scenario := range fixture.Responses {
		result, err := decodeGenerateContentResponse(scenario.Body)
		actual := map[string]any{}
		if err == nil {
			text := ""
			for _, part := range result.Parts {
				if !part.IsReasoning {
					text += part.Text
				}
			}
			actual = map[string]any{"text": text, "reason": result.ProviderFinishReason, "id": result.ResponseID, "model": result.ServedModel, "usage": result.Usage}
		} else {
			var reported *textgen.ProviderReportedError
			if errors.As(err, &reported) {
				actual["tokens"] = reported.ErrorTokens
			} else {
				actual["invalid"] = true
			}
		}
		encoded, err := json.Marshal(actual)
		require.NoError(t, err)
		require.JSONEq(t, string(scenario.Expected), string(encoded))
	}
}
