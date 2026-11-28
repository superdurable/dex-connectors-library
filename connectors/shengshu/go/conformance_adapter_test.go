// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package shengshu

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
	t.Helper()
	credentials := Credentials{APIKey: sdkgo.NewSecretString("secret-api-key")}
	config := Config{}
	if strings.HasSuffix(scenario.Name, "-credential-unavailable") {
		credentials.APIKey = sdkgo.NewSecretString("")
	}
	if strings.HasSuffix(scenario.Name, "-oversize") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getTaskStatus": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetTaskStatus(), testConnection),
	}}
}
