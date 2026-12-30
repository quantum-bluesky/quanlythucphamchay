export function registerInventoryControllerEvents(contract) {
  const {
    state,
    dom,
    actions,
    renderers,
    queries,
    utils,
  } = contract;

  const canAdjustInventoryDirectly = () => {
    const permissions = new Set((state.admin?.permissions || []).map((entry) => String(entry || "").trim()));
    return Boolean(state.admin?.isAdmin || permissions.has("inventory_adjust_manage"));
  };

  const requireInventoryAdjustAccess = () => {
    if (canAdjustInventoryDirectly()) {
      return true;
    }
    actions.showToast("Tài khoản này không có quyền chỉnh trực tiếp ở màn tồn kho.", true);
    return false;
  };

  const resolveProductFromLookup = (rawText) => {
    const text = String(rawText || "").trim();
    if (!text) return null;

    const parts = text.split("-");
    const idStr = parts[parts.length - 1];
    const parsedId = parseInt(idStr?.trim(), 10);
    if (parsedId) {
      const p = state.products.find((item) => item.id === parsedId);
      if (p) return p;
    }

    if (queries.resolveProductFromText) {
      try {
        const p = queries.resolveProductFromText(text);
        if (p) return p;
      } catch (_) {}
    }

    const norm = utils.normalizeLookup ? utils.normalizeLookup(text) : text.toLowerCase().trim();
    const exact = state.products.find((p) => (utils.normalizeLookup ? utils.normalizeLookup(p.name) : p.name.toLowerCase().trim()) === norm);
    if (exact) return exact;

    const matches = state.products.filter((p) => (utils.normalizeLookup ? utils.normalizeLookup(p.name) : p.name.toLowerCase().trim()).includes(norm));
    if (matches.length === 1) return matches[0];

    return null;
  };

  const updateProductLookupUnitSelect = (productOrText) => {
    if (!dom.productLookupUnitSelect) return;
    let product = null;
    if (productOrText && typeof productOrText === "object" && productOrText.id) {
      product = productOrText;
    } else {
      product = resolveProductFromLookup(productOrText !== undefined ? productOrText : dom.productLookupInput?.value);
    }

    const escape = utils.escapeHtml || ((str) => String(str ?? ""));

    if (product && product.unit) {
      const currentSelectedFactor = dom.productLookupUnitSelect.value;
      const baseUnitLabel = `${escape(product.unit)} (gốc)`;
      const conversionOptions = (product.unit_conversions || []).map((conv) => (
        `<option value="${conv.conversion_factor}" data-unit-name="${escape(conv.from_unit)}">${escape(conv.from_unit)} (1=${conv.conversion_factor})</option>`
      )).join("");

      dom.productLookupUnitSelect.innerHTML = `
        <option value="1" data-unit-name="${escape(product.unit)}">${baseUnitLabel}</option>
        ${conversionOptions}
      `;
      if (currentSelectedFactor && dom.productLookupUnitSelect.querySelector(`option[value="${currentSelectedFactor}"]`)) {
        dom.productLookupUnitSelect.value = currentSelectedFactor;
      }
    } else {
      dom.productLookupUnitSelect.innerHTML = '<option value="1">Đơn vị (gốc)</option>';
    }
  };

  if (dom.productLookupInput) {
    dom.productLookupInput.addEventListener("input", (event) => {
      updateProductLookupUnitSelect(event.target.value);
    });
    dom.productLookupInput.addEventListener("change", (event) => {
      updateProductLookupUnitSelect(event.target.value);
    });
  }

  updateProductLookupUnitSelect();

  dom.quickTransactionForm.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-transaction]");
    if (!button) return;

    // Issue #175: Xuất tất cả để giảm tồn kho về 0 cho mặt hàng đã chọn (chỉ dành cho Admin)
    if (button.dataset.transaction === "clear-all") {
      if (!requireInventoryAdjustAccess()) return;

      const rawText = (dom.productLookupInput?.value || "").trim();
      if (!rawText) {
        actions.showToast("Vui lòng chọn sản phẩm cần xuất tất cả.", true);
        return;
      }

      const product = resolveProductFromLookup(rawText);
      if (!product) {
        actions.showToast("Không tìm thấy sản phẩm phù hợp.", true);
        return;
      }

      // Issue #176: round 6 chữ số để loại float noise từ SUM REAL trong SQLite
      // (ví dụ product.current_stock = 0.010000000000000009 sau khi xuất 0.99 từ 1.0)
      const currentStock = Math.round(Number(product.current_stock || 0) * 1e6) / 1e6;

      if (currentStock <= 0) {
        const formattedStock = utils.formatQuantity ? utils.formatQuantity(currentStock) : String(currentStock);
        actions.showToast(`Mặt hàng "${product.name}" hiện không có tồn kho để xuất (tồn: ${formattedStock}).`, true);
        return;
      }

      const formattedStock = utils.formatQuantity ? utils.formatQuantity(currentStock) : String(currentStock);
      const confirmed = window.confirm(`Xác nhận xuất tất cả ${formattedStock} ${product.unit} của mặt hàng "${product.name}" để giảm tồn kho về 0?`);
      if (!confirmed) return;

      const note = (dom.noteInput?.value || "").trim();
      const reason = note || "Xuất tất cả để giảm tồn về 0";

      try {
        await actions.submitTransaction(
          "out",
          product.name,
          currentStock,
          note,
          {
            directAdjustment: true,
            adjustmentReason: reason,
          }
        );
      } catch (error) {
        actions.showToast(error.message, true);
      }
      return;
    }

    if (!dom.quickTransactionForm.reportValidity()) return;

    try {
      await actions.submitTransaction(
        button.dataset.transaction,
        dom.productLookupInput.value,
        Number(dom.quantityInput.value) * Number(dom.productLookupUnitSelect ? dom.productLookupUnitSelect.value : 1),
        dom.noteInput.value,
        {
          directAdjustment: true,
          adjustmentReason: dom.noteInput.value,
        }
      );
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.productGrid.addEventListener("click", async (event) => {
    const actionButton = event.target.closest("[data-product-action]");
    if (actionButton) {
      const productId = Number(actionButton.dataset.productId);
      if (actionButton.dataset.productAction === "toggle-expand") {
        state.expandedProductId = state.expandedProductId === productId ? null : productId;
        renderers.renderProducts();
        return;
      }
      if (actionButton.dataset.productAction === "start-price-edit") {
        if (!Boolean(state.admin?.isAdmin)) {
          actions.showToast("Chỉ Master Admin mới được sửa giá nhập.", true);
          return;
        }
        state.expandedProductId = productId;
        state.editingPriceId = productId;
        renderers.renderProducts();
        utils.syncPriceWarningGroups(dom.productGrid);
        return;
      }
      if (actionButton.dataset.productAction === "cancel-price-edit") {
        state.editingPriceId = null;
        renderers.renderProducts();
        return;
      }
      if (actionButton.dataset.productAction === "create-receipt") {
        if (!requireInventoryAdjustAccess()) return;
        actions.openInventoryReceiptDraft(productId);
        renderers.renderInventoryReceiptSection();
        actions.focusInventoryReceiptSection();
        return;
      }
      if (actionButton.dataset.productAction === "open-movement-history") {
        try {
          await actions.openProductMovementHistory(productId);
        } catch (error) {
          actions.showToast(error.message, true);
        }
        return;
      }
    }

    const inventoryFlowButton = event.target.closest("[data-inventory-flow]");
    if (inventoryFlowButton) {
      try {
        if (inventoryFlowButton.dataset.inventoryFlow === "out") {
          actions.startInventoryOutFlow(inventoryFlowButton.dataset.productId);
          return;
        }
        if (inventoryFlowButton.dataset.inventoryFlow === "in") {
          actions.startInventoryInFlow(inventoryFlowButton.dataset.productId);
          return;
        }
      } catch (error) {
        actions.showToast(error.message, true);
        return;
      }
    }

    const relatedCartButton = event.target.closest("[data-open-related-cart]");
    if (relatedCartButton) {
      actions.setActiveCart(relatedCartButton.dataset.openRelatedCart);
      actions.switchMenu("create-order");
      actions.focusActiveCartPanel();
      actions.showToast("Đã mở đơn chờ xuất.");
      return;
    }

    const relatedPurchaseButton = event.target.closest("[data-open-related-purchase]");
    if (relatedPurchaseButton) {
      actions.setActivePurchase(relatedPurchaseButton.dataset.openRelatedPurchase);
      actions.switchMenu("purchases");
      actions.focusPurchasePanel();
      actions.showToast("Đã mở phiếu nhập chờ.");
      return;
    }

    const savePriceButton = event.target.closest("[data-save-price]");
    if (savePriceButton) {
      if (!Boolean(state.admin?.isAdmin)) {
        actions.showToast("Chỉ Master Admin mới được sửa giá nhập.", true);
        return;
      }
      const productId = savePriceButton.dataset.savePrice;
      const input = dom.productGrid.querySelector(`[data-price-input="${productId}"]`);
      if (!input || input.value === "") {
        actions.showToast("Hãy nhập giá hợp lệ.", true);
        return;
      }
      try {
        await actions.updateProductPrice(productId, input.value);
      } catch (error) {
        actions.showToast(error.message, true);
      }
      return;
    }

    const prefillButton = event.target.closest("[data-prefill]");
    if (prefillButton) {
      if (!requireInventoryAdjustAccess()) return;
      actions.prefillProduct(prefillButton.dataset.prefill);
      return;
    }

    const inventoryLinkButton = event.target.closest("[data-inventory-link]");
    if (inventoryLinkButton) {
      const product = queries.getProductById(inventoryLinkButton.dataset.productId);
      if (!product) {
        actions.showToast("Không tìm thấy sản phẩm.", true);
        return;
      }

      if (inventoryLinkButton.dataset.inventoryLink === "orders") {
        state.orderSearchTerm = product.name;
        dom.orderSearchInput.value = product.name;
        state.pagination.orders = 1;
        actions.switchMenu("orders");
        renderers.renderCartQueue();
        return;
      }

      if (inventoryLinkButton.dataset.inventoryLink === "purchases") {
        state.purchaseSearchTerm = product.name;
        dom.purchaseSearchInput.value = product.name;
        state.pagination.purchaseSuggestions = 1;
        state.pagination.purchaseOrders = 1;
        actions.switchMenu("purchases");
        renderers.renderPurchaseSuggestions();
        renderers.renderPurchaseOrders();
        return;
      }
    }

    const quantityApplyButton = event.target.closest("[data-quantity-apply]");
    if (quantityApplyButton) {
      if (!requireInventoryAdjustAccess()) return;
      const productId = Number(quantityApplyButton.dataset.product);
      const input = dom.productGrid.querySelector(`[data-quantity-input="${productId}"]`);
      const quantity = Number(input?.value);
      if (!Number.isFinite(quantity) || quantity <= 0) {
        actions.showToast("Hãy nhập số lượng hợp lệ.", true);
        return;
      }
      const reason = queries.getInventoryAdjustmentReason(productId);
      if (!reason) {
        actions.showToast("Phải nhập lý do khi chỉnh tồn trực tiếp.", true);
        return;
      }

      try {
        const product = queries.getProductById(productId);
        await actions.submitTransaction(quantityApplyButton.dataset.quantityApply, product?.name || "", quantity, "", {
          directAdjustment: true,
          adjustmentReason: reason,
        });
        actions.setInventoryAdjustmentReason(productId, "");
      } catch (error) {
        actions.showToast(error.message, true);
      }
      return;
    }

    const deltaButton = event.target.closest("[data-delta]");
    if (!deltaButton) return;
    if (!requireInventoryAdjustAccess()) return;

    const delta = Number(deltaButton.dataset.delta);
    const productId = Number(deltaButton.dataset.product);
    const transactionType = delta > 0 ? "in" : "out";
    const reason = queries.getInventoryAdjustmentReason(productId);
    if (!reason) {
      actions.showToast("Phải nhập lý do khi chỉnh tồn trực tiếp.", true);
      return;
    }

    try {
      const product = queries.getProductById(productId);
      await actions.submitTransaction(transactionType, product?.name || "", Math.abs(delta), "", {
        directAdjustment: true,
        adjustmentReason: reason,
      });
      actions.setInventoryAdjustmentReason(productId, "");
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.productGrid.addEventListener("input", (event) => {
    const priceInput = event.target.closest("[data-price-warning-input]");
    if (priceInput) {
      utils.syncPriceWarningGroup(priceInput.closest("[data-price-warning-group]"));
    }
    const reasonInput = event.target.closest("[data-adjust-reason-input]");
    if (!reasonInput) return;
    actions.setInventoryAdjustmentReason(reasonInput.dataset.adjustReasonInput, reasonInput.value);
  });

  dom.productGrid.addEventListener("change", (event) => {
    const sortSelect = event.target.closest("[data-inventory-sort]");
    if (!sortSelect) return;
    state.inventorySortMode = sortSelect.value || "name";
    state.pagination.inventory = 1;
    renderers.renderProducts();
  });

  dom.productGrid.addEventListener("keydown", async (event) => {
    if (event.key === "Enter" && event.target.matches("[data-quantity-input]")) {
      if (!requireInventoryAdjustAccess()) return;
      event.preventDefault();
      const productId = event.target.dataset.quantityInput;
      const applyButton = dom.productGrid.querySelector(`[data-quantity-apply="in"][data-product="${productId}"]`);
      applyButton?.click();
      return;
    }

    if (event.key !== "Enter" || !event.target.matches("[data-price-input]")) return;
    if (!Boolean(state.admin?.isAdmin)) {
      actions.showToast("Chỉ Master Admin mới được sửa giá nhập.", true);
      return;
    }

    event.preventDefault();
    try {
      await actions.updateProductPrice(event.target.dataset.priceInput, event.target.value);
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.searchInput.addEventListener("input", (event) => {
    state.searchTerm = event.target.value;
    state.pagination.inventory = 1;
    renderers.renderProducts();
  });

  dom.inventoryHistoryToggleButton?.addEventListener("click", () => {
    state.inventoryHistoryCollapsed = !state.inventoryHistoryCollapsed;
    renderers.renderTransactions();
    if (!state.inventoryHistoryCollapsed) {
      actions.focusInventoryHistorySection();
    }
  });

  dom.inventoryHistoryShortcutButton?.addEventListener("click", async () => {
    try {
      await actions.openProductMovementHistory();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.transactionList?.addEventListener("click", async (event) => {
    const linkButton = event.target.closest("[data-transaction-document-code]");
    if (!linkButton) return;
    try {
      await actions.openInventoryHistoryDocument(
        linkButton.dataset.transactionDocumentType,
        linkButton.dataset.transactionDocumentCode
      );
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.productMovementForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      await actions.submitProductMovementFilters();
      renderers.renderProductMovementScreen();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.productMovementResetButton?.addEventListener("click", async () => {
    try {
      await actions.resetProductMovementFilters();
      renderers.renderProductMovementScreen();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.productMovementCreateReceiptButton?.addEventListener("click", () => {
    if (!requireInventoryAdjustAccess()) return;
    const productId = Number(state.productMovementHistory?.productId || 0);
    if (!productId) {
      actions.showToast("Hãy chọn sản phẩm trước khi tạo phiếu điều chỉnh.", true);
      return;
    }
    actions.openInventoryReceiptDraft(productId);
    renderers.renderInventoryReceiptSection();
    actions.focusInventoryReceiptSection();
  });

  dom.productMovementList?.addEventListener("click", async (event) => {
    const linkButton = event.target.closest("[data-transaction-document-code]");
    if (!linkButton) return;
    try {
      await actions.openInventoryHistoryDocument(
        linkButton.dataset.transactionDocumentType,
        linkButton.dataset.transactionDocumentCode
      );
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.inventoryReceiptToggleButton?.addEventListener("click", () => {
    state.inventoryReceiptDraft.collapsed = !state.inventoryReceiptDraft.collapsed;
    renderers.renderInventoryReceiptSection();
    if (!state.inventoryReceiptDraft.collapsed) {
      actions.focusInventoryReceiptSection();
    }
  });

  dom.inventoryReceiptAddButton?.addEventListener("click", () => {
    if (!requireInventoryAdjustAccess()) return;
    try {
      actions.addInventoryReceiptDraftItem(
        dom.inventoryReceiptProductInput.value,
        dom.inventoryReceiptDeltaInput.value,
        dom.inventoryReceiptBatchCodeInput?.value,
        dom.inventoryReceiptExpiryDateInput?.value
      );
      renderers.renderInventoryReceiptSection();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.inventoryReceiptTypeSelect?.addEventListener("change", (event) => {
    state.inventoryReceiptDraft.adjustmentType = event.target.value || "inventory_adjustment";
  });

  dom.inventoryReceiptDateInput?.addEventListener("input", (event) => {
    state.inventoryReceiptDraft.documentDate = event.target.value || "";
  });

  dom.inventoryReceiptReasonInput?.addEventListener("input", (event) => {
    state.inventoryReceiptDraft.reason = event.target.value;
  });

  dom.inventoryReceiptNoteInput?.addEventListener("input", (event) => {
    state.inventoryReceiptDraft.note = event.target.value;
  });

  dom.inventoryReceiptProductInput?.addEventListener("input", (event) => {
    state.inventoryReceiptDraft.productText = event.target.value;
  });

  dom.inventoryReceiptDeltaInput?.addEventListener("input", (event) => {
    state.inventoryReceiptDraft.quantityDelta = event.target.value;
  });

  dom.inventoryReceiptBatchCodeInput?.addEventListener("input", (event) => {
    state.inventoryReceiptDraft.batchCode = event.target.value;
  });

  dom.inventoryReceiptExpiryDateInput?.addEventListener("input", (event) => {
    state.inventoryReceiptDraft.expiryDate = event.target.value;
  });

  dom.inventoryReceiptItems?.addEventListener("click", (event) => {
    const button = event.target.closest("[data-inventory-receipt-action]");
    if (!button) return;
    if (button.dataset.inventoryReceiptAction === "remove") {
      state.inventoryReceiptDraft.items = state.inventoryReceiptDraft.items.filter(
        (item) => item.id !== button.dataset.itemId
      );
      renderers.renderInventoryReceiptSection();
    }
  });

  dom.inventoryReceiptClearButton?.addEventListener("click", () => {
    actions.resetInventoryReceiptDraft({ keepCollapsed: false });
    renderers.renderInventoryReceiptSection();
  });

  dom.inventoryReceiptSubmitButton?.addEventListener("click", async () => {
    if (!requireInventoryAdjustAccess()) return;
    try {
      await actions.submitInventoryReceiptDraft();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  const resolveExpiringWithinDays = () => {
    const raw = Number(dom.expiringBatchesDaysInput?.value ?? state.expiringBatchesWithinDays ?? 30);
    const days = Number.isFinite(raw) && raw >= 0 ? Math.floor(raw) : 30;
    state.expiringBatchesWithinDays = days;
    if (dom.expiringBatchesDaysInput) {
      dom.expiringBatchesDaysInput.value = String(days);
    }
    return days;
  };

  const loadExpiringBatches = async () => {
    const days = resolveExpiringWithinDays();
    state.expiringBatchesOpen = true;
    renderers.renderExpiringBatchesSection();
    try {
      state.expiringBatchesData = await actions.apiRequest(`/api/inventory/expiring-batches?within_days=${days}`);
    } catch (error) {
      actions.showToast(error.message, true);
    }
    renderers.renderExpiringBatchesSection();
  };

  dom.inventoryTabBar?.addEventListener("click", async (event) => {
    const tabBtn = event.target.closest("[data-inventory-tab]");
    if (!tabBtn) return;
    const nextTab = String(tabBtn.dataset.inventoryTab || "stock");
    if (!["stock", "expiry", "stocktake", "adjustment"].includes(nextTab)) return;
    state.inventoryTab = nextTab;
    if (nextTab === "expiry") {
      renderers.renderInventoryTabs?.();
      await loadExpiringBatches();
      return;
    }
    if (nextTab === "stocktake") {
      state.stocktakeOpen = true;
      renderers.renderInventoryTabs?.();
      renderers.renderStocktakeSection();
      return;
    }
    if (nextTab === "adjustment") {
      state.inventoryReceiptDraft.collapsed = false;
      renderers.renderInventoryTabs?.();
      renderers.renderInventoryReceiptSection();
      return;
    }
    renderers.renderInventoryTabs?.();
  });

  dom.expiringBatchesApplyButton?.addEventListener("click", async () => {
    await loadExpiringBatches();
  });

  dom.expiringBatchesDaysInput?.addEventListener("change", async () => {
    await loadExpiringBatches();
  });

  dom.expiringBatchesDaysInput?.addEventListener("keydown", async (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      await loadExpiringBatches();
    }
  });

  dom.expiringBatchesToggleButton?.addEventListener("click", async () => {
    state.expiringBatchesOpen = !Boolean(state.expiringBatchesOpen);
    renderers.renderExpiringBatchesSection();
    if (state.expiringBatchesOpen) {
      await loadExpiringBatches();
    }
  });

  dom.stocktakeToggleButton?.addEventListener("click", () => {
    state.stocktakeOpen = !Boolean(state.stocktakeOpen);
    renderers.renderStocktakeSection();
  });

  dom.stocktakeAddItemButton?.addEventListener("click", () => {
    if (!requireInventoryAdjustAccess()) return;
    const text = String(dom.stocktakeProductInput?.value || "").trim().toLowerCase();
    const product = state.products.find((p) => String(p.name || "").trim().toLowerCase() === text)
      || state.products.find((p) => String(p.name || "").trim().toLowerCase().includes(text));
    if (!product) {
      actions.showToast("Vui lòng chọn đúng sản phẩm cần kiểm kê.", true);
      return;
    }
    const actualRaw = dom.stocktakeActualQtyInput?.value;
    const actualQuantity = Number(actualRaw);
    if (actualRaw === "" || !Number.isFinite(actualQuantity) || actualQuantity < 0) {
      actions.showToast("Số lượng tồn thực tế phải >= 0.", true);
      return;
    }
    const existing = (state.stocktakeItems || []).find((entry) => Number(entry.productId) === Number(product.id));
    if (existing) {
      existing.actualQuantity = actualQuantity;
    } else {
      state.stocktakeItems.push({
        productId: Number(product.id),
        productName: product.name,
        unit: product.unit,
        currentStock: Number(product.current_stock || 0),
        actualQuantity,
      });
    }
    if (dom.stocktakeProductInput) dom.stocktakeProductInput.value = "";
    if (dom.stocktakeActualQtyInput) dom.stocktakeActualQtyInput.value = "";
    renderers.renderStocktakeSection();
  });

  dom.stocktakeItemsList?.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-stocktake-remove-index]");
    if (!btn) return;
    const idx = Number(btn.dataset.stocktakeRemoveIndex || -1);
    if (idx >= 0) {
      state.stocktakeItems.splice(idx, 1);
      renderers.renderStocktakeSection();
    }
  });

  dom.stocktakeSubmitButton?.addEventListener("click", async () => {
    if (!requireInventoryAdjustAccess()) return;
    const items = Array.isArray(state.stocktakeItems) ? state.stocktakeItems : [];
    if (!items.length) {
      actions.showToast("Chưa có dòng kiểm kê nào.", true);
      return;
    }
    try {
      const note = String(dom.stocktakeNoteInput?.value || "").trim();
      const data = await actions.apiRequest("/api/inventory/stocktake", {
        method: "POST",
        body: JSON.stringify({
          items: items.map((item) => ({
            product_id: item.productId,
            actual_quantity: item.actualQuantity,
          })),
          reason: note || "Kiểm kê kho theo đợt",
          note,
        }),
      });
      state.stocktakeItems = [];
      if (dom.stocktakeNoteInput) dom.stocktakeNoteInput.value = "";
      await actions.refreshData();
      renderers.renderStocktakeSection();
      actions.showToast(data.message || "Đã lưu phiếu kiểm kê.");
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });
}
