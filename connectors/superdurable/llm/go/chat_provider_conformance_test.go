// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package llm_test

import (
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/superdurable/llm/go"
	"github.com/superdurable/dex-connectors-library/sdkgo/textgen"
	"github.com/superdurable/dex-connectors-library/sdkgo/textgen/textgentest"
)

func TestNamedChatProviderRequestsMatchLanguagePorts(t *testing.T) {
	const path = "testdata/chat-provider-requests.json"
	raw, err := os.ReadFile(path)
	require.NoError(t, err)
	var fixture struct {
		Input llm.GenerateTextRequest `json:"input"`
		Cases []struct {
			Provider        llm.Provider            `json:"provider"`
			Model           string                  `json:"model"`
			ReasoningEffort textgen.ReasoningEffort `json:"reasoningEffort,omitempty"`
			Temperature     *float64                `json:"temperature,omitempty"`
			Body            json.RawMessage         `json:"body,omitempty"`
		} `json:"cases"`
	}
	require.NoError(t, json.Unmarshal(raw, &fixture))
	require.NotEmpty(t, fixture.Cases)
	for i, scenario := range fixture.Cases {
		t.Run(fmt.Sprintf("%s-%s-%d", scenario.Provider, scenario.Model, i), func(t *testing.T) {
			recorder := &productionRequestRecorder{}
			for _, served := range servedProviders {
				if served.provider == scenario.Provider {
					recorder.reply = served.dialect.GeneratedReply(textgentest.GeneratedReply{Text: `{"answer":"yes"}`, ServedModel: scenario.Model, ResponseID: "sample"})
					break
				}
			}
			client, err := llm.New(llm.Config{Provider: scenario.Provider, Model: scenario.Model}, routingCredentials(), llm.WithHTTPClient(&http.Client{Transport: recorder}))
			require.NoError(t, err)
			input := fixture.Input
			input.ReasoningEffort = scenario.ReasoningEffort
			input.Temperature = scenario.Temperature
			result := runRoutingGenerateText(t, client, input)
			if len(recorder.requests) == 0 {
				require.Equal(t, llm.GenerateTextBranchDefect, result.Branch)
				require.Empty(t, scenario.Body)
				return
			}
			require.Equal(t, llm.GenerateTextBranchGenerated, result.Branch, "%+v", result.Failure)
			require.Len(t, recorder.requests, 1)
			var actual json.RawMessage
			require.NoError(t, json.NewDecoder(recorder.requests[0].Body).Decode(&actual))
			require.JSONEq(t, string(scenario.Body), string(actual))
		})
	}
}
