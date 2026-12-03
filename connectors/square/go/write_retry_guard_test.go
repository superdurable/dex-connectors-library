// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package square

import (
	"errors"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

func TestUnavailableCredentialsSelectDefectOnlyBeforeAnyPossibleSend(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(writer http.ResponseWriter, request *http.Request) {
		t.Errorf("unexpected provider request %s %s", request.Method, request.URL.Path)
		writer.WriteHeader(http.StatusInternalServerError)
	}))
	defer server.Close()
	client, err := New(Config{BaseURL: server.URL}, sdkgo.StaticCredentialProvider[Credentials]{testConnection: Credentials{}}, WithHTTPClient(server.Client()))
	require.NoError(t, err)
	runs := map[string]func(*conformanceAttemptContext) (sdkgo.BranchID, error){
		"completePayment": func(context *conformanceAttemptContext) (sdkgo.BranchID, error) {
			result, runErr := sdkgo.RunMutation(context, client.CompletePayment(), testConnection, CompletePaymentInput{PaymentID: "pay_101"})
			return result.Branch, runErr
		},
		"cancelPayment": func(context *conformanceAttemptContext) (sdkgo.BranchID, error) {
			result, runErr := sdkgo.RunMutation(context, client.CancelPayment(), testConnection, CancelPaymentInput{PaymentID: "pay_101"})
			return result.Branch, runErr
		},
		"updateOrder": func(context *conformanceAttemptContext) (sdkgo.BranchID, error) {
			result, runErr := sdkgo.RunMutation(context, client.UpdateOrder(), testConnection, UpdateOrderInput{OrderID: "order_101", Version: 1, ReferenceID: "web_102"})
			return result.Branch, runErr
		},
	}
	for operation, run := range runs {
		t.Run(operation, func(t *testing.T) {
			branch, firstErr := run(&conformanceAttemptContext{attempt: 1})
			require.NoError(t, firstErr)
			require.Equal(t, sdkgo.DefectBranchID, branch)

			branch, laterErr := run(&conformanceAttemptContext{attempt: 2})
			var retry *sdkgo.RetryError
			require.True(t, errors.As(laterErr, &retry), "later attempt must retry, got branch %q and error %v", branch, laterErr)
			require.Equal(t, sdkgo.FailureAuthentication, retry.Failure.Kind)
			require.Empty(t, branch)
		})
	}
}
