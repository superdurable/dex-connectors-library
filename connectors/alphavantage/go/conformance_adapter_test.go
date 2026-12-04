// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package alphavantage

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-over-limit") {
		config.MaxResponseBytes = 12
	}
	credentials := sdkgo.StaticCredentialProvider[Credentials]{testConnection: {APIKey: sdkgo.NewSecretString(testAPIKey)}}
	if strings.HasSuffix(scenario.Name, "-missing-key") {
		delete(credentials, testConnection)
	}
	client, err := New(config, credentials, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getGlobalQuote":          newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetGlobalQuote(), testConnection),
		"getTimeSeriesDaily":      newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetTimeSeriesDaily(), testConnection),
		"searchSymbols":           newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.SearchSymbols(), testConnection),
		"getCurrencyExchangeRate": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetCurrencyExchangeRate(), testConnection),
		"getMarketStatus":         newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetMarketStatus(), testConnection),
		"getTopGainersLosers":     newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetTopGainersLosers(), testConnection),
	}}
}
