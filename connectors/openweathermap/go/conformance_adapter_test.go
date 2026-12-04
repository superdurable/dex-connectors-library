// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package openweathermap

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	config := Config{BaseURL: endpoint}
	if scenario.Name == "getForecast-oversized" {
		config.MaxResponseBytes = 16
	}
	key := testAPIKey
	if scenario.Name == "getCurrentWeather-missing-key" {
		key = ""
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		testConnection: {APIKey: sdkgo.NewSecretString(key)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getCurrentWeather": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetCurrentWeather(), testConnection),
		"getForecast":       newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetForecast(), testConnection),
	}}
}
