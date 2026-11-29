// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package submail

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
	appID, appKey := "test-app-id", "test-app-key"
	if scenario.Name == "getSMSBalance-defect" {
		appID, appKey = "", ""
	}
	if scenario.Name == "getSMSBalance-encoded-form" {
		appID, appKey = "app+20%", "test&key+中文="
	}
	credentials := Credentials{AppID: appID, AppKey: sdkgo.NewSecretString(appKey)}
	config := Config{BaseURL: endpoint}
	if strings.HasPrefix(scenario.Name, "getSMSBalance-oversized") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getSMSBalance": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetSMSBalance(), testConnection),
	}}
}
