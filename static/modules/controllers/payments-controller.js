export function registerPaymentsControllerEvents(contract) {
  const {
    state,
    dom,
    actions,
    renderers,
  } = contract;

  function setSelectedDocumentId(kind, documentId) {
    if (kind === "purchase") {
      state.paymentManagement.selectedSupplierDocumentId = documentId;
      state.paymentManagement.activeTab = "suppliers";
      return;
    }
    state.paymentManagement.selectedCustomerDocumentId = documentId;
    state.paymentManagement.activeTab = "customers";
  }

  function getPaymentFormValues() {
    const formRoot = dom.paymentDetailPanel?.querySelector("[data-payment-form-root]");
    if (!formRoot) {
      throw new Error("Không tìm thấy biểu mẫu thanh toán cần lưu.");
    }
    return {
      kind: String(formRoot.dataset.paymentKind || "").trim(),
      documentId: String(formRoot.dataset.documentId || "").trim(),
      paidAmount: String(formRoot.querySelector('[data-payment-form-field="paidAmount"]')?.value || "").trim(),
      paidAt: String(formRoot.querySelector('[data-payment-form-field="paidAt"]')?.value || "").trim(),
      paymentMethod: String(formRoot.querySelector('[data-payment-form-field="paymentMethod"]')?.value || "").trim(),
      paymentNote: String(formRoot.querySelector('[data-payment-form-field="paymentNote"]')?.value || "").trim(),
    };
  }

  dom.paymentDebtsToggleButton?.addEventListener("click", async () => {
    const nextOpen = !Boolean(state.paymentManagement?.debtsOpen);
    state.paymentManagement.debtsOpen = nextOpen;
    if (nextOpen && typeof actions.loadPaymentDebtsReport === "function") {
      try {
        await actions.loadPaymentDebtsReport();
      } catch (error) {
        actions.showToast(error.message, true);
      }
    }
    renderers.renderPaymentsScreen();
  });

  dom.paymentDebtsBody?.addEventListener("click", (event) => {
    const target = event.target.closest("[data-debt-filter-name]");
    if (!target) return;
    const name = String(target.dataset.debtFilterName || "").trim();
    if (!name) return;
    state.paymentSearchTerm = name;
    state.paymentManagement.filter = "unpaid";
    state.pagination.paymentCustomers = 1;
    state.pagination.paymentSuppliers = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentTabBar?.addEventListener("click", (event) => {
    const button = event.target.closest("[data-payment-tab]");
    if (!button) {
      return;
    }
    const tab = button.dataset.paymentTab === "suppliers" ? "suppliers" : "customers";
    state.paymentManagement.activeTab = tab;
    state.pagination[tab === "suppliers" ? "paymentSuppliers" : "paymentCustomers"] = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentsSearchInput?.addEventListener("input", (event) => {
    state.paymentSearchTerm = event.target.value || "";
    state.pagination.paymentCustomers = 1;
    state.pagination.paymentSuppliers = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentFilterSelect?.addEventListener("change", (event) => {
    state.paymentManagement.filter = event.target.value || "unpaid";
    state.pagination.paymentCustomers = 1;
    state.pagination.paymentSuppliers = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentMethodFilter?.addEventListener("change", (event) => {
    state.paymentManagement.methodFilter = event.target.value || "all";
    state.pagination.paymentCustomers = 1;
    state.pagination.paymentSuppliers = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentDateFrom?.addEventListener("change", (event) => {
    state.paymentManagement.dateFrom = event.target.value || "";
    state.pagination.paymentCustomers = 1;
    state.pagination.paymentSuppliers = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentDateTo?.addEventListener("change", (event) => {
    state.paymentManagement.dateTo = event.target.value || "";
    state.pagination.paymentCustomers = 1;
    state.pagination.paymentSuppliers = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentResetFiltersButton?.addEventListener("click", () => {
    state.paymentSearchTerm = "";
    state.paymentManagement.filter = "unpaid";
    state.paymentManagement.methodFilter = "all";
    state.paymentManagement.dateFrom = "";
    state.paymentManagement.dateTo = "";
    state.pagination.paymentCustomers = 1;
    state.pagination.paymentSuppliers = 1;
    renderers.renderPaymentsScreen();
  });

  dom.paymentDocumentList?.addEventListener("click", (event) => {
    const button = event.target.closest("[data-payment-list-action]");
    if (!button) {
      return;
    }
    const action = String(button.dataset.paymentListAction || "").trim();
    const kind = String(button.dataset.paymentKind || "").trim();
    const documentId = String(button.dataset.documentId || "").trim();
    if (!documentId) {
      return;
    }
    if (action === "select") {
      setSelectedDocumentId(kind, documentId);
      renderers.renderPaymentsScreen();
      return;
    }
    if (action === "open") {
      if (kind === "purchase") {
        actions.openPurchaseDocumentById(documentId);
        return;
      }
      actions.openOrderDocumentById(documentId);
    }
  });

  dom.paymentDetailPanel?.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-payment-action]");
    if (!button) {
      return;
    }
    const action = String(button.dataset.paymentAction || "").trim();
    const kind = String(button.dataset.paymentKind || "").trim();
    const documentId = String(button.dataset.documentId || "").trim();
    if (!documentId) {
      return;
    }
    if (action === "open-document") {
      if (kind === "purchase") {
        actions.openPurchaseDocumentById(documentId);
        return;
      }
      actions.openOrderDocumentById(documentId);
      return;
    }
    if (!["mark-paid", "save-payment", "save-partial"].includes(action)) {
      return;
    }
    const values = getPaymentFormValues();
    const isPartialAction = action === "save-partial";
    const parsedPaidAmount = Number(values.paidAmount || 0);
    if (isPartialAction && (!Number.isFinite(parsedPaidAmount) || parsedPaidAmount <= 0)) {
      actions.showToast("Vui lòng nhập số tiền đã trả lớn hơn 0.", true);
      return;
    }
    try {
      if (values.kind === "purchase") {
        const data = await actions.updatePurchasePaymentDetails(values.documentId, {
          paymentStatus: isPartialAction ? "partial" : "paid",
          paidAmount: isPartialAction ? parsedPaidAmount : undefined,
          paidAt: values.paidAt,
          paymentMethod: values.paymentMethod,
          paymentNote: values.paymentNote,
        });
        setSelectedDocumentId("purchase", values.documentId);
        if (state.paymentManagement?.debtsOpen && typeof actions.loadPaymentDebtsReport === "function") {
          await actions.loadPaymentDebtsReport();
        }
        renderers.renderAll();
        actions.showToast(data.message || "Đã cập nhật thanh toán phiếu nhập.");
        return;
      }
      const data = await actions.updateCartPaymentDetails(values.documentId, {
        paymentStatus: isPartialAction ? "partial" : "paid",
        paidAmount: isPartialAction ? parsedPaidAmount : undefined,
        paidAt: values.paidAt,
        paymentMethod: values.paymentMethod,
        paymentNote: values.paymentNote,
      });
      setSelectedDocumentId("cart", values.documentId);
      if (state.paymentManagement?.debtsOpen && typeof actions.loadPaymentDebtsReport === "function") {
        await actions.loadPaymentDebtsReport();
      }
      renderers.renderAll();
      actions.showToast(data.message || "Đã cập nhật thanh toán đơn hàng.");
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });
}
