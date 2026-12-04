// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package llm_test

import (
	"encoding/json"
	"net/http"
	"os"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/superdurable/llm/go"
	"github.com/superdurable/dex-connectors-library/sdkgo/textgen/textgentest"
)

func TestGeminiPortRequestConformance(t *testing.T) {
	const path = "testdata/gemini.json"
	raw, err := os.ReadFile(path)
	require.NoError(t, err)
	var fixture struct {
		Requests []struct {
			Model string                  `json:"model"`
			Input llm.GenerateTextRequest `json:"input"`
			Path  string                  `json:"path,omitempty"`
			Body  json.RawMessage         `json:"body,omitempty"`
		} `json:"requests"`
		Responses json.RawMessage `json:"responses"`
	}
	require.NoError(t, json.Unmarshal(raw, &fixture))
	require.NotEmpty(t, fixture.Requests)
	for _, scenario := range fixture.Requests {
		t.Run(scenario.Model, func(t *testing.T) {
			recorder := &productionRequestRecorder{reply: geminiDialect.GeneratedReply(textgentest.GeneratedReply{Text: `{"answer":"yes","count":1}`, ServedModel: "served", ResponseID: "sample"})}
			client, err := llm.New(llm.Config{Provider: llm.ProviderGemini, Model: scenario.Model}, routingCredentials(), llm.WithHTTPClient(&http.Client{Transport: recorder}))
			require.NoError(t, err)
			result := runRoutingGenerateText(t, client, scenario.Input)
			if len(recorder.requests) == 0 {
				require.Equal(t, llm.GenerateTextBranchDefect, result.Branch)
				require.Empty(t, scenario.Body)
				return
			}
			require.Equal(t, llm.GenerateTextBranchGenerated, result.Branch, "%+v", result.Failure)
			require.Len(t, recorder.requests, 1)
			request := recorder.requests[0]
			var actual json.RawMessage
			require.NoError(t, json.NewDecoder(request.Body).Decode(&actual))
			require.Equal(t, scenario.Path, request.URL.Path)
			require.JSONEq(t, string(scenario.Body), string(actual))
		})
	}
}
