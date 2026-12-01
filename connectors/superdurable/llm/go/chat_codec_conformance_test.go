// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package llm_test

import (
	"encoding/json"
	"errors"
	"io"
	"os"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo/providerhttp"
	"github.com/superdurable/dex-connectors-library/sdkgo/textgen"
	"github.com/superdurable/dex-connectors-library/sdkgo/textgen/openaichat"
)

type chatCodecOutcome struct {
	Deltas                  []string
	Text, Reason, ID, Model string
	Refusal                 bool
	Usage                   textgen.Usage
	Error                   string
	Tokens                  []string
}

func TestChatCodecPortConformance(t *testing.T) {
	contents, err := os.ReadFile("testdata/chat-completions.json")
	require.NoError(t, err)
	var cases []struct {
		Name, Body string
		Stream     bool
		Expected   chatCodecOutcome
	}
	require.NoError(t, json.Unmarshal(contents, &cases))
	require.NotEmpty(t, cases)
	format, err := openaichat.NewWireFormat(&openaichat.Profile{ProviderName: "gateway", Streaming: openaichat.StreamingPolicyAlways})
	require.NoError(t, err)
	for _, scenario := range cases {
		t.Run(scenario.Name, func(t *testing.T) {
			actual := chatCodecOutcome{Deltas: []string{}}
			var result textgen.DecodedResponse
			var decodeErr error
			if scenario.Stream {
				events := providerhttp.NewServerSentEventReader(strings.NewReader(scenario.Body), 65536, 4096)
				result, decodeErr = format.DecodeStream(events, func(delta string) error { actual.Deltas = append(actual.Deltas, delta); return nil })
			} else {
				result, decodeErr = format.DecodeResponse([]byte(scenario.Body))
			}
			if decodeErr != nil {
				var reported *textgen.ProviderReportedError
				switch {
				case errors.As(decodeErr, &reported):
					actual.Error, actual.Tokens = "reported", reported.ErrorTokens
				case errors.Is(decodeErr, io.ErrUnexpectedEOF):
					actual.Error = "unexpectedEnd"
				default:
					actual.Error = "invalid"
				}
			} else {
				for _, part := range result.Parts {
					if !part.IsReasoning {
						actual.Text += part.Text
					}
				}
				actual.Reason, actual.ID, actual.Model = result.ProviderFinishReason, result.ResponseID, result.ServedModel
				actual.Refusal, actual.Usage = result.IsRefusal, result.Usage
			}
			require.Equal(t, scenario.Expected, actual)
		})
	}
}
