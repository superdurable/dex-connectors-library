// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package square

import (
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"net/http"
	"net/url"
	"strconv"
	"time"

	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex-connectors-library/sdkgo/providerhttp"
)

// CreatePaymentInput records a cash or external payment without persisting payment tokens in a Dex Flow.
type CreatePaymentInput struct {
	// SourceID is CASH or EXTERNAL; payment tokens must not be persisted in Flow input.
	SourceID string `json:"sourceId"`
	// AmountMoney is the positive payment amount in minor currency units.
	AmountMoney Money `json:"amountMoney"`
}

// UpdatePaymentInput changes the amount of an approved payment.
type UpdatePaymentInput struct {
	// PaymentID identifies an approved Square payment.
	PaymentID string `json:"paymentId"`
	// AmountMoney is the replacement amount in minor currency units.
	AmountMoney Money `json:"amountMoney"`
}

// CancelPaymentInput identifies an approved payment to void.
type CancelPaymentInput struct {
	// PaymentID identifies the approved Square payment.
	PaymentID string `json:"paymentId"`
}

// CompletePaymentInput identifies an approved payment to capture.
type CompletePaymentInput struct {
	// PaymentID identifies the approved Square payment.
	PaymentID string `json:"paymentId"`
}

// CreatePaymentOperation creates a Square payment.
type CreatePaymentOperation struct{ client *Client }

// UpdatePaymentOperation updates an approved Square payment.
type UpdatePaymentOperation struct{ client *Client }

// CancelPaymentOperation voids an approved Square payment.
type CancelPaymentOperation struct{ client *Client }

// CompletePaymentOperation captures an approved Square payment.
type CompletePaymentOperation struct{ client *Client }

// CreatePayment binds the createPayment Mutation to this client.
func (client *Client) CreatePayment() CreatePaymentOperation { return CreatePaymentOperation{client} }

// UpdatePayment binds the updatePayment Mutation to this client.
func (client *Client) UpdatePayment() UpdatePaymentOperation { return UpdatePaymentOperation{client} }

// CancelPayment binds the cancelPayment Mutation to this client.
func (client *Client) CancelPayment() CancelPaymentOperation { return CancelPaymentOperation{client} }

// CompletePayment binds the completePayment Mutation to this client.
func (client *Client) CompletePayment() CompletePaymentOperation {
	return CompletePaymentOperation{client}
}

// Definition returns the manifest-generated contract.
func (CreatePaymentOperation) Definition() sdkgo.MutationDefinition { return CreatePaymentDefinition }

// Definition returns the manifest-generated contract.
func (UpdatePaymentOperation) Definition() sdkgo.MutationDefinition { return UpdatePaymentDefinition }

// Definition returns the manifest-generated contract.
func (CancelPaymentOperation) Definition() sdkgo.MutationDefinition { return CancelPaymentDefinition }

// Definition returns the manifest-generated contract.
func (CompletePaymentOperation) Definition() sdkgo.MutationDefinition {
	return CompletePaymentDefinition
}

// IdempotencyKey derives a Square-compatible key from the stable Dex call ID.
func (CreatePaymentOperation) IdempotencyKey(callID sdkgo.CallID, _ CreatePaymentInput) sdkgo.IdempotencyKey {
	return squarePaymentKey(callID)
}

// IdempotencyKey derives a Square-compatible key from the stable Dex call ID.
func (UpdatePaymentOperation) IdempotencyKey(callID sdkgo.CallID, _ UpdatePaymentInput) sdkgo.IdempotencyKey {
	return squarePaymentKey(callID)
}

// IdempotencyKey binds retries of this cancellation to one Dex call.
func (CancelPaymentOperation) IdempotencyKey(callID sdkgo.CallID, _ CancelPaymentInput) sdkgo.IdempotencyKey {
	return squarePaymentKey(callID)
}

// IdempotencyKey binds retries of this capture to one Dex call.
func (CompletePaymentOperation) IdempotencyKey(callID sdkgo.CallID, _ CompletePaymentInput) sdkgo.IdempotencyKey {
	return squarePaymentKey(callID)
}

func squarePaymentKey(callID sdkgo.CallID) sdkgo.IdempotencyKey {
	hash := sha256.Sum256([]byte(callID))
	return sdkgo.IdempotencyKey("dex-" + hex.EncodeToString(hash[:20]))
}

// Invoke creates a payment using the same provider key on every attempt.
func (operation CreatePaymentOperation) Invoke(call sdkgo.Call, input CreatePaymentInput) sdkgo.MutationAttempt[Payment] {
	if (input.SourceID != "CASH" && input.SourceID != "EXTERNAL") || input.AmountMoney.Amount <= 0 || input.AmountMoney.Currency == "" {
		return paymentWriteDefect("createPayment", CreatePaymentBranchDefect)
	}
	body := map[string]any{"source_id": input.SourceID, "amount_money": input.AmountMoney, "idempotency_key": call.IdempotencyKey}
	return executePaymentWrite(operation.client, call, paymentWriteRequest{
		operation:      "createPayment",
		method:         http.MethodPost,
		path:           "/payments",
		body:           body,
		successBranch:  CreatePaymentBranchCreated,
		rejectedBranch: CreatePaymentBranchProviderRejected,
		invalidBranch:  CreatePaymentBranchInvalidResponse,
		defectBranch:   CreatePaymentBranchDefect,
	})
}

// Invoke replaces the approved payment amount using the same provider key on every attempt.
func (operation UpdatePaymentOperation) Invoke(call sdkgo.Call, input UpdatePaymentInput) sdkgo.MutationAttempt[Payment] {
	if !validPathSegment(input.PaymentID) || input.AmountMoney.Amount <= 0 || input.AmountMoney.Currency == "" {
		return paymentWriteDefect("updatePayment", UpdatePaymentBranchDefect)
	}
	body := map[string]any{"payment": map[string]any{"amount_money": input.AmountMoney}, "idempotency_key": call.IdempotencyKey}
	return executePaymentWrite(operation.client, call, paymentWriteRequest{
		operation:      "updatePayment",
		method:         http.MethodPut,
		path:           "/payments/" + url.PathEscape(input.PaymentID),
		body:           body,
		successBranch:  UpdatePaymentBranchUpdated,
		rejectedBranch: UpdatePaymentBranchProviderRejected,
		invalidBranch:  UpdatePaymentBranchInvalidResponse,
		defectBranch:   UpdatePaymentBranchDefect,
		notFoundBranch: UpdatePaymentBranchNotFound,
		paymentID:      input.PaymentID,
	})
}

// Invoke voids an approved payment and confirms a lost response by reading its state.
func (operation CancelPaymentOperation) Invoke(call sdkgo.Call, input CancelPaymentInput) sdkgo.MutationAttempt[Payment] {
	if !validPathSegment(input.PaymentID) {
		return paymentWriteDefect("cancelPayment", CancelPaymentBranchDefect)
	}
	return executePaymentWrite(operation.client, call, paymentWriteRequest{
		operation:          "cancelPayment",
		method:             http.MethodPost,
		path:               "/payments/" + url.PathEscape(input.PaymentID) + "/cancel",
		successBranch:      CancelPaymentBranchCanceled,
		rejectedBranch:     CancelPaymentBranchProviderRejected,
		invalidBranch:      CancelPaymentBranchInvalidResponse,
		defectBranch:       CancelPaymentBranchDefect,
		notFoundBranch:     CancelPaymentBranchNotFound,
		paymentID:          input.PaymentID,
		confirmationStatus: "CANCELED",
	})
}

// Invoke captures an approved payment and confirms a lost response by reading its state.
func (operation CompletePaymentOperation) Invoke(call sdkgo.Call, input CompletePaymentInput) sdkgo.MutationAttempt[Payment] {
	if !validPathSegment(input.PaymentID) {
		return paymentWriteDefect("completePayment", CompletePaymentBranchDefect)
	}
	return executePaymentWrite(operation.client, call, paymentWriteRequest{
		operation:          "completePayment",
		method:             http.MethodPost,
		path:               "/payments/" + url.PathEscape(input.PaymentID) + "/complete",
		body:               map[string]any{},
		successBranch:      CompletePaymentBranchCompleted,
		rejectedBranch:     CompletePaymentBranchProviderRejected,
		invalidBranch:      CompletePaymentBranchInvalidResponse,
		defectBranch:       CompletePaymentBranchDefect,
		notFoundBranch:     CompletePaymentBranchNotFound,
		paymentID:          input.PaymentID,
		confirmationStatus: "COMPLETED",
	})
}

type paymentWriteRequest struct {
	operation          string
	method             string
	path               string
	body               map[string]any
	successBranch      sdkgo.BranchID
	notFoundBranch     sdkgo.BranchID
	rejectedBranch     sdkgo.BranchID
	invalidBranch      sdkgo.BranchID
	defectBranch       sdkgo.BranchID
	paymentID          string
	confirmationStatus string
}

func paymentWriteDefect(operation string, branch sdkgo.BranchID) sdkgo.MutationAttempt[Payment] {
	return sdkgo.NewMutationBranch(branch, Payment{}, failureFor(operation, sdkgo.FailureValidation, "payment input is invalid"), sdkgo.Receipt{})
}

func executePaymentWrite(client *Client, call sdkgo.Call, write paymentWriteRequest) sdkgo.MutationAttempt[Payment] {
	var payload []byte
	if write.body != nil {
		var err error
		payload, err = json.Marshal(write.body)
		if err != nil {
			return paymentWriteDefect(write.operation, write.defectBranch)
		}
	}
	request, err := http.NewRequestWithContext(call.Context, write.method, client.baseURL+write.path, bytes.NewReader(payload))
	if err != nil {
		return paymentWriteDefect(write.operation, write.defectBranch)
	}
	request.Header.Set("Accept", "application/json")
	if write.body != nil {
		request.Header.Set("Content-Type", "application/json")
	}
	authorization := client.authorize(call, write.operation, request, write.defectBranch, write.rejectedBranch, write.invalidBranch)
	if authorization.failure != nil {
		return sdkgo.NewMutationBranch(authorization.branch, Payment{}, authorization.failure, sdkgo.Receipt{})
	}
	response, err := client.httpClient.Do(request)
	if err != nil {
		return confirmPaymentWrite(client, call, write, "provider write response was unavailable")
	}
	defer func() { _ = response.Body.Close() }()
	switch {
	case response.StatusCode == http.StatusTooManyRequests:
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureRateLimit, "provider rate limited the write"), providerhttp.ParseRetryAfter(response.Header.Get("Retry-After"), time.Now()))
	case response.StatusCode == http.StatusServiceUnavailable:
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureAvailability, "provider write is temporarily unavailable"), providerhttp.ParseRetryAfter(response.Header.Get("Retry-After"), time.Now()))
	case response.StatusCode == http.StatusRequestTimeout || response.StatusCode >= 500:
		return confirmPaymentWrite(client, call, write, "provider write outcome is unavailable")
	case response.StatusCode == http.StatusNotFound && write.notFoundBranch != "":
		if isDefiniteSquareWriteRefusal(response, client.maxResponseBytes) {
			return sdkgo.NewMutationBranch(write.notFoundBranch, Payment{}, failureFor(write.operation, sdkgo.FailureNotFound, "payment was not found"), sdkgo.Receipt{})
		}
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureAvailability, "provider write outcome is unknown"), 0)
	case response.StatusCode == http.StatusUnauthorized:
		if isDefiniteSquareWriteRefusal(response, client.maxResponseBytes) {
			return sdkgo.NewMutationBranch(write.rejectedBranch, Payment{}, failureFor(write.operation, sdkgo.FailureAuthentication, "provider rejected credentials"), sdkgo.Receipt{})
		}
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureAvailability, "provider write outcome is unknown"), 0)
	case response.StatusCode == http.StatusForbidden:
		if isDefiniteSquareWriteRefusal(response, client.maxResponseBytes) {
			return sdkgo.NewMutationBranch(write.rejectedBranch, Payment{}, failureFor(write.operation, sdkgo.FailureAuthorization, "provider denied access"), sdkgo.Receipt{})
		}
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureAvailability, "provider write outcome is unknown"), 0)
	case response.StatusCode < 200 || response.StatusCode >= 300:
		if isDefiniteSquareWriteRefusal(response, client.maxResponseBytes) {
			if write.confirmationStatus != "" {
				return reconcilePaymentRefusal(client, call, write, response.StatusCode)
			}
			return sdkgo.NewMutationBranch(write.rejectedBranch, Payment{}, failureFor(write.operation, sdkgo.FailureProviderRejection, "provider rejected write with HTTP "+strconv.Itoa(response.StatusCode)), sdkgo.Receipt{})
		}
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureAvailability, "provider write outcome is unknown"), 0)
	}
	body, err := providerhttp.ReadBoundedBody(response.Body, client.maxResponseBytes)
	if errors.Is(err, providerhttp.ErrBodyTooLarge) {
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureResponseTooLarge, "provider response exceeded the configured limit"), 0)
	}
	if err != nil {
		return confirmPaymentWrite(client, call, write, "provider response was interrupted")
	}
	payment, err := decodeGetPaymentResponse(body)
	if err != nil || !write.confirmsPayment(payment) {
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureProtocol, "provider response did not confirm the requested payment"), 0)
	}
	return sdkgo.NewMutationBranch(write.successBranch, payment, nil, sdkgo.Receipt{})
}

func confirmPaymentWrite(client *Client, call sdkgo.Call, write paymentWriteRequest, message string) sdkgo.MutationAttempt[Payment] {
	if write.confirmationStatus != "" {
		if readBack, payment := readPaymentWriteConfirmation(client, call, write); readBack == paymentReadBackConfirmed {
			return sdkgo.NewMutationBranch(write.successBranch, payment, nil, sdkgo.Receipt{})
		}
	}
	return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureAvailability, message), 0)
}

// reconcilePaymentRefusal reads the payment because Square refuses a repeated
// capture or void that an earlier attempt already applied.
func reconcilePaymentRefusal(client *Client, call sdkgo.Call, write paymentWriteRequest, statusCode int) sdkgo.MutationAttempt[Payment] {
	readBack, payment := readPaymentWriteConfirmation(client, call, write)
	switch readBack {
	case paymentReadBackConfirmed:
		return sdkgo.NewMutationBranch(write.successBranch, payment, nil, sdkgo.Receipt{})
	case paymentReadBackContradicted:
		return sdkgo.NewMutationBranch(write.rejectedBranch, Payment{}, failureFor(write.operation, sdkgo.FailureProviderRejection, "provider rejected write with HTTP "+strconv.Itoa(statusCode)), sdkgo.Receipt{})
	default:
		return sdkgo.NewMutationRetry[Payment](*failureFor(write.operation, sdkgo.FailureAvailability, "provider refusal could not be checked against the payment status"), 0)
	}
}

type paymentReadBack int

const (
	paymentReadBackUnavailable paymentReadBack = iota
	paymentReadBackConfirmed
	paymentReadBackContradicted
)

func readPaymentWriteConfirmation(client *Client, call sdkgo.Call, write paymentWriteRequest) (paymentReadBack, Payment) {
	paymentPath := "/payments/" + url.PathEscape(write.paymentID)
	request, err := http.NewRequestWithContext(call.Context, http.MethodGet, client.baseURL+paymentPath, nil)
	if err != nil {
		return paymentReadBackUnavailable, Payment{}
	}
	request.Header.Set("Accept", "application/json")
	authorization := client.authorize(call, write.operation, request, write.defectBranch, write.rejectedBranch, write.invalidBranch)
	if authorization.failure != nil {
		return paymentReadBackUnavailable, Payment{}
	}
	response, err := client.httpClient.Do(request)
	if err != nil {
		return paymentReadBackUnavailable, Payment{}
	}
	defer func() { _ = response.Body.Close() }()
	if response.StatusCode != http.StatusOK {
		return paymentReadBackUnavailable, Payment{}
	}
	body, err := providerhttp.ReadBoundedBody(response.Body, client.maxResponseBytes)
	if err != nil {
		return paymentReadBackUnavailable, Payment{}
	}
	payment, err := decodeGetPaymentResponse(body)
	if err != nil || payment.ID != write.paymentID {
		return paymentReadBackUnavailable, Payment{}
	}
	if !write.confirmsPayment(payment) {
		return paymentReadBackContradicted, Payment{}
	}
	return paymentReadBackConfirmed, payment
}

func (write paymentWriteRequest) confirmsPayment(payment Payment) bool {
	return (write.paymentID == "" || payment.ID == write.paymentID) &&
		(write.confirmationStatus == "" || payment.Status == write.confirmationStatus)
}
