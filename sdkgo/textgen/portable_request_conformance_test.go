// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package textgen_test

import (
	"bytes"
	"encoding/json"
	"os"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo/textgen"
)

func TestPortableRequestConformance(t *testing.T) {
	contents, err := os.ReadFile("../../conformance/textgen/requests.json")
	require.NoError(t, err)
	var fixture struct {
		Cases []struct {
			Name    string
			Valid   bool
			Request textgen.TextGenerationRequest
		}
	}
	decoder := json.NewDecoder(bytes.NewReader(contents))
	decoder.UseNumber()
	require.NoError(t, decoder.Decode(&fixture))
	require.NotEmpty(t, fixture.Cases)
	for _, scenario := range fixture.Cases {
		t.Run(scenario.Name, func(t *testing.T) {
			failure := textgen.ValidatePortableRequest(scenario.Request)
			require.Equal(t, scenario.Valid, failure == nil)
		})
	}
}

func TestStructuredAnswerConformance(t *testing.T) {
	contents, err := os.ReadFile("../../conformance/textgen/answers.json")
	require.NoError(t, err)
	var fixture struct {
		Cases []struct {
			Name, Text string
			Schema     map[string]any
			Expected   *string
		}
	}
	decoder := json.NewDecoder(bytes.NewReader(contents))
	decoder.UseNumber()
	require.NoError(t, decoder.Decode(&fixture))
	require.NotEmpty(t, fixture.Cases)
	for _, scenario := range fixture.Cases {
		t.Run(scenario.Name, func(t *testing.T) {
			var request textgen.TextGenerationRequest
			if scenario.Schema != nil {
				request.StructuredOutput = &textgen.StructuredOutput{Name: "answer", Schema: scenario.Schema}
			}
			actual, err := textgen.ExtractStructuredAnswer(request, scenario.Text)
			if scenario.Expected == nil {
				require.Error(t, err)
				return
			}
			require.NoError(t, err)
			require.Equal(t, *scenario.Expected, actual)
		})
	}
}
