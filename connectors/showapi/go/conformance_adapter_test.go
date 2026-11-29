// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package showapi

import (
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"net/http"
	"strings"
	"testing"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()

	credentials := Credentials{AppKey: sdkgo.NewSecretString("secretKey")}
	if strings.HasSuffix(scenario.Name, "-invalid-key") {
		credentials.AppKey = sdkgo.NewSecretString("")
	}
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-oversized") {
		config.MaxResponseBytes = 8
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"lookupAreaCodes": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.LookupAreaCodes(), testConnection),
	}}
}
