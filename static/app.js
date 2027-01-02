import { STORAGE_KEYS, LEGACY_STORAGE_KEYS, SYNC_COLLECTION_KEYS, state } from "./modules/app-state.js";
import {
  summaryCards,
  productGrid,
  transactionList,
  inventoryHistorySection,
  inventoryHistoryWrap,
  inventoryHistoryToggleButton,
  inventoryHistoryShortcutButton,
  productMovementForm,
  productMovementProductInput,
  productMovementFromDateInput,
  productMovementToDateInput,
  productMovementTypeSelect,
  productMovementSortSelect,
  productMovementKeywordInput,
  productMovementResetButton,
  productMovementSummaryCards,
  productMovementStatus,
  productMovementMeta,
  productMovementList,
  productMovementCreateReceiptButton,
  inventoryTabBar,
  inventoryListPanel,
  expiringBatchesSection,
  expiringBatchesDaysInput,
  expiringBatchesApplyButton,
  expiringBatchesToggleButton,
  expiringBatchesBody,
  stocktakeSection,
  stocktakeToggleButton,
  stocktakeBody,
  stocktakeProductInput,
  stocktakeActualQtyInput,
  stocktakeAddItemButton,
  stocktakeItemsList,
  stocktakeNoteInput,
  stocktakeSubmitButton,
  inventoryReceiptSection,
  inventoryReceiptWrap,
  inventoryReceiptToggleButton,
  inventoryReceiptEntryForm,
  inventoryReceiptProductInput,
  inventoryReceiptDeltaInput,
  inventoryReceiptBatchCodeInput,
  inventoryReceiptExpiryDateInput,
  inventoryReceiptAddButton,
  inventoryReceiptTypeSelect,
  inventoryReceiptDateInput,
  inventoryReceiptReasonInput,
  inventoryReceiptNoteInput,
  inventoryReceiptItems,
  inventoryReceiptSubmitButton,
  inventoryReceiptClearButton,
  productLookupInput,
  productLookupUnitSelect,
  productOptions,
  quickTransactionForm,
  quickClearAllStockButton,
  productForm,
  productImageUpload,
  uploadProductImageButton,
  toast,
  onlineOrderNoticeButton,
  onlineOrderNoticeCount,
  searchInput,
  quantityInput,
  noteInput,
  quickPanel,
  quickPanelToggle,
  menuPanel,
  menuToggleButton,
  viewSections,
  customerLookupInput,
  salesNoteInput,
  customerOptions,
  openCartButton,
  createNewCartButton,
  draftCartBadge,
  salesSearchInput,
  salesProductList,
  quickSalePanel,
  activeCartPanel,
  bulkCustomerLookupInput,
  bulkAddCustomerButton,
  bulkOrderSearchInput,
  bulkOrderSummaryBar,
  bulkOrderPermissionNotice,
  bulkOrderRequestsPanel,
  bulkOrderResultSummary,
  bulkOrderList,
  bulkOrderSaveDraftButton,
  bulkOrderCommitValidButton,
  bulkItemPickerModal,
  bulkItemPickerCloseButton,
  bulkItemPickerSearchInput,
  bulkItemPickerList,
  selectedCartSection,
  selectedCartToggleButton,
  selectedCartSummaryNote,
  selectedCartWrap,
  cartItemsList,
  showArchivedCarts,
  showCancelledOrders,
  showPaidOrders,
  orderSearchInput,
  orderSourceFilter,
  orderDetailPanel,
  cartQueueList,
  customerForm,
  customerNameInput,
  customerPhoneInput,
  customerAddressInput,
  customerZaloInput,
  customerAvatarInput,
  customerAvatarPreview,
  customerZaloIdInput,
  customerZaloGroupInput,
  customerFormCancelButton,
  customerFormSection,
  customerFormWrap,
  customerFormToggleButton,
  customerSearchInput,
  customerDetailPanel,
  customerList,
  productManageSearchInput,
  productManageList,
  productHistoryList,
  productDetailEditor,
  productRecipeEditor,
  productFormCancelButton,
  productSyncBatchExpiryButton,
  productUnitConversionsContainer,
  productAddUnitConversionButton,
  productDefaultPurchaseUnitSelect,
  productDefaultSaleUnitSelect,
  productsSection,
  productFormSection,
  productFormWrap,
  productFormToggleButton,
  productHistorySection,
  productHistoryWrap,
  productHistoryToggleButton,
  productHistoryActorInput,
  productHistoryStartDateInput,
  productHistoryEndDateInput,
  purchaseSupplierInput,
  purchaseNoteInput,
  createPurchaseDraftButton,
  togglePurchasePanelButton,
  quickPurchasePanel,
  purchasePanel,
  purchaseSupplierMenuButton,
  purchaseSearchInput,
  purchaseSuggestionList,
  purchaseOrderList,
  purchasesSection,
  purchasesPanel,
  purchaseCustomerCard,
  purchaseSuggestionToolbar,
  purchaseOrdersCard,
  showCancelledPurchases,
  showPaidPurchases,
  procurementStatusPanel,
  procurementPlannerList,
  procurementExtraPanel,
  procurementReviewPanel,
  procurementRefreshButton,
  procurementCreateSelectedButton,
  procurementReviewButton,
  procurementStartBatchButton,
  procurementFinishBatchButton,
  supplierOptions,
  supplierForm,
  supplierNameInput,
  supplierPhoneInput,
  supplierAddressInput,
  supplierNoteInput,
  supplierFormCancelButton,
  supplierFormSection,
  supplierFormWrap,
  supplierFormToggleButton,
  supplierSearchInput,
  supplierDetailPanel,
  supplierList,
  paymentsSection,
  paymentTabBar,
  paymentsSearchInput,
  paymentFilterSelect,
  paymentMethodFilter,
  paymentDateFrom,
  paymentDateTo,
  paymentResetFiltersButton,
  paymentDebtsToggleButton,
  paymentDebtsSummaryText,
  paymentDebtsBody,
  paymentSummaryCards,
  paymentDetailPanel,
  paymentDocumentList,
  reportMonthInput,
  reportStartDateInput,
  reportEndDateInput,
  reportRangeSelect,
  refreshReportsButton,
  clearReportDateFilterButton,
  reportSummaryCards,
  reportNetProfitSummary,
  expenseForm,
  expenseDateInput,
  expenseCategoryInput,
  expenseAmountInput,
  expenseNoteInput,
  reportExpenseList,
  reportMonthTrend,
  forecastList,
  reportProductActivity,
  reportReceiptHistorySection,
  reportReceiptSearchInput,
  reportReceiptReferenceOptions,
  reportReceiptHistoryList,
  reportsSection,
  reportFiltersSection,
  reportFiltersWrap,
  reportFiltersToggleButton,
  reportTrendSection,
  reportForecastSection,
  deletedProductList,
  deletedCustomerList,
  deletedSupplierList,
  adminLoginPanel,
  adminModulePanel,
  publicWebConfigForm,
  publicWebThumbMobile,
  publicWebThumbPc,
  publicWebBannerUrl,
  publicWebThemeColor,
  adminSessionHeader,
  adminLoginForm,
  adminUsernameInput,
  adminPasswordInput,
  adminQuickUserSelect,
  adminSessionUserLabel,
  adminSwitchUserSelect,
  adminLogoutButton,
  adminBackupButton,
  adminTestMailButton,
  adminTestMailStatus,
  adminRestoreDbFile,
  adminRestoreButton,
  adminLegacyAuditRefreshButton,
  adminLegacyApplySafeFixesButton,
  adminLegacyAuditSummary,
  adminLegacySafeFixList,
  adminLegacyManualReviewList,
  scrollTopButton,
  scrollBottomButton,
  navBackButton,
  navForwardButton,
  openHelpButton,
  screenToolbox,
  floatingSearchDock,
  floatingSearchToggle,
  floatingSearchInput,
  helpModal,
  helpModalBody,
  closeHelpButton,
  auditHistoryModal,
  auditHistoryModalBody,
  closeAuditHistoryButton,
  globalBusyOverlay,
  globalBusyCard,
  globalBusyLabel,
  globalBusyMessage,
  globalBusyActions,
  globalBusyRetryButton,
  activeScreenBarTitle,
  appVersionButton,
  appVersionLabel,
  aboutContent,
  mobileQuery,
  createOrderSection,
  createOrderPanel,
  createOrderCustomerCard,
  salesSearchToolbar,
  searchClearRefreshers,
  documentActionDateModal,
  documentActionDateKicker,
  documentActionDateTitle,
  documentActionDateMessage,
  documentActionDateLabel,
  documentActionDateInput,
  documentActionDateForm,
  documentActionDateCancelButton,
  documentActionDateConfirmButton,
  documentActionDateCloseButton,
  btnProductFormChangeBaseUnit,
  changeBaseUnitModal,
  changeBaseUnitForm,
  changeBaseUnitProductId,
  changeBaseUnitProductName,
  changeBaseUnitOldUnit,
  changeBaseUnitCurrentStock,
  changeBaseUnitCurrentPrice,
  changeBaseUnitCurrentSalePrice,
  changeBaseUnitNewUnitInput,
  changeBaseUnitSuggestedList,
  changeBaseUnitRateOldToNew,
  changeBaseUnitRateNewToOld,
  changeBaseUnitKeepOldCheck,
  changeBaseUnitCancelButton,
  changeBaseUnitConfirmButton,
  changeBaseUnitCloseButton,
  previewNewStock,
  previewNewThreshold,
  previewNewPrice,
  previewNewSalePrice,
} from "./modules/dom.js";
import { SCREEN_HELP, SCREEN_META, FLOATING_SEARCH_CONFIG } from "./modules/screen-config.js";
import { createCoreUi } from "./modules/ui/core-ui.js";
import { createProductsUi } from "./modules/ui/products-ui.js";
import { createInventoryUi } from "./modules/ui/inventory-ui.js";
import { createSalesDomainHelpers } from "./modules/domain-helpers/sales-domain.js";
import { createPurchasesDomainHelpers } from "./modules/domain-helpers/purchases-domain.js";
import { createInventoryDomainHelpers } from "./modules/domain-helpers/inventory-domain.js";
import { createSyncRuntimeHelpers } from "./modules/sync-runtime.js";
import { createEntityProductMutationHelpers } from "./modules/entity-product-mutations.js";
import { createNavigationRuntimeHelpers } from "./modules/navigation-runtime.js";
import { createSalesUi } from "./modules/ui/sales-ui.js";
import { createBulkOrdersUi } from "./modules/ui/bulk-orders-ui.js";
import { createPurchasesUi } from "./modules/ui/purchases-ui.js";
import { createEntitiesUi } from "./modules/ui/entities-ui.js";
import { createPaymentsUi } from "./modules/ui/payments-ui.js";
import { createReportsAdminUi } from "./modules/ui/reports-admin-ui.js";
import { registerCoreControllerEvents } from "./modules/controllers/core-controller.js";
import { registerProductsControllerEvents } from "./modules/controllers/products-controller.js";
import { registerInventoryControllerEvents } from "./modules/controllers/inventory-controller.js";
import { registerSalesControllerEvents } from "./modules/controllers/sales-controller.js";
import { registerBulkOrdersControllerEvents } from "./modules/controllers/bulk-orders-controller.js";
import { registerPurchasesControllerEvents } from "./modules/controllers/purchases-controller.js";
import { registerEntitiesControllerEvents } from "./modules/controllers/entities-controller.js";
import { registerPaymentsControllerEvents } from "./modules/controllers/payments-controller.js";
import { registerReportsAdminControllerEvents } from "./modules/controllers/reports-admin-controller.js";
import {
  formatQuantity,
  formatCurrency,
  formatDate,
  formatMonthLabel,
  formatDateOnly,
  getPriceWarningAlerts,
  escapeHtml,
  renderOverflowMenu,
  renderPriceWarningMarkup,
  normalizeText,
  normalizeLookup,
  syncPriceWarningGroup,
  syncPriceWarningGroups,
} from "./modules/utils.js";

const pendingPersistCollections = new Set();
let persistScheduled = false;
let isRefreshingState = false;
let latestSyncUpdatedAt = {};
let latestRuntimeVersion = null;
let currentAppInfo = {
  name: document.title || "Quản lý thực phẩm chay",
  version: "",
};
const appShell = document.querySelector(".app-shell");
const APP_ROOT_URL = new URL("../", import.meta.url);
let autoRefreshTimer = null;
let autoRefreshInFlight = false;
let skipNextPurchaseSupplierChangePersist = false;
let procurementLockHeartbeatTimer = null;
let procurementLockHeartbeatInFlight = false;
let procurementLockHeartbeatFailureNotified = false;
let procurementBatchExitInFlight = false;
let coreUi = null;
let productsUi = null;
let inventoryUi = null;
let salesDomainHelpers = null;
let purchasesDomainHelpers = null;
let inventoryDomainHelpers = null;
let syncRuntimeHelpers = null;
let entityProductMutationHelpers = null;
let navigationRuntimeHelpers = null;
let salesUi = null;
let bulkOrdersUi = null;
let purchasesUi = null;
let entitiesUi = null;
let paymentsUi = null;
let reportsAdminUi = null;
let stickyLayoutUpdateFrame = 0;
let stickyLayoutResizeObserver = null;
let paginationResizeFrame = 0;
let lastResponsiveViewportWidth = window.innerWidth;
let lastResponsiveViewportHeight = window.innerHeight;
let deferredResponsivePaginationRender = false;
let deferredResponsivePaginationRenderTimer = 0;
const procurementLockAlertNodes = new Map();
window.__QLTPCHAY_APP_READY = false;
const AUTO_REFRESH_INTERVAL_MS = 8000;
const PROCUREMENT_LOCK_HEARTBEAT_INTERVAL_MS = 60000;
const LOGIN_GUARD_EVENT_TYPES = ["click", "submit", "change", "input", "keydown", "focusin"];
const PAGINATION_PAGE_SIZE_OPTIONS = [25, 50, 100];
const GLOBAL_SAVING_UI_MESSAGE = "Đang lưu thay đổi...";
const GLOBAL_SAVING_UI_DETAIL = "Vui lòng chờ trạng thái cập nhật xong trước khi thao tác tiếp.";
const PROCUREMENT_LOCK_ALERT_TARGETS = {
  inventory: '[data-menu-section="inventory"] .inventory-panel',
  "create-order": '[data-menu-section="create-order"] .sales-panel',
  orders: '[data-menu-section="orders"] .orders-panel',
  purchases: '[data-menu-section="purchases"] .purchases-panel',
  suppliers: '[data-menu-section="suppliers"] .suppliers-panel',
};
const PROCUREMENT_LOCK_ALERT_MESSAGES = {
  inventory: "Các luồng thiếu hàng sẽ được điều hướng sang màn Xử lý nhập thiếu cho tới khi kỳ gom kết thúc.",
  "create-order": "Nếu đơn đang thiếu hàng, app sẽ đưa bạn sang màn Xử lý nhập thiếu thay vì tạo phiếu nhập nhanh theo từng đơn.",
  orders: "Nếu cần xử lý thiếu hàng cho đơn, app sẽ đưa bạn sang màn Xử lý nhập thiếu cho tới khi kỳ gom kết thúc.",
  purchases: "Màn này đang siết quyền tạo mới và sửa cấu trúc phiếu Nháp/Đã đặt theo owner của lock batch.",
  suppliers: "Nếu đang bổ sung NCC cho kỳ gom, bạn có thể quay lại planner hoặc màn Nhập hàng mà vẫn giữ nguyên batch mode.",
};
const PAGINATION_GROUP_MAP = {
  inventory: "items",
  productManage: "items",
  salesProducts: "items",
  customers: "items",
  purchaseSuggestions: "items",
  suppliers: "items",
  reportProducts: "items",
  reportForecast: "items",
  deletedProducts: "items",
  deletedCustomers: "items",
  deletedSuppliers: "items",
  orders: "documents",
  purchaseOrders: "documents",
  paymentCustomers: "documents",
  paymentSuppliers: "documents",
  reportReceipts: "documents",
};
let savingUiLockCount = 0;
const pendingSavingUiReleases = [];
const savingUiInertNodes = new Set();
const bulkOrderUiHelpers = {
  getCustomerDraftHint: () => null,
  getCanCreateBulkDraft: () => true,
  getCanCommitBulkOrders: () => true,
  getCanManageBulkOrderRequests: () => false,
  getRequiresBulkOrderApproval: () => false,
};

function setBusyPageInert(active) {
  if (!globalBusyOverlay) {
    return;
  }
  if (!active) {
    savingUiInertNodes.forEach((node) => {
      node.inert = false;
    });
    savingUiInertNodes.clear();
    return;
  }
  if (savingUiInertNodes.size) {
    return;
  }
  Array.from(document.body.children).forEach((node) => {
    if (!(node instanceof HTMLElement) || node === globalBusyOverlay || node.inert) {
      return;
    }
    node.inert = true;
    savingUiInertNodes.add(node);
  });
}

function applySavingUiState(message = GLOBAL_SAVING_UI_MESSAGE, detail = GLOBAL_SAVING_UI_DETAIL) {
  const isBusy = savingUiLockCount > 0;
  if (globalBusyLabel) {
    globalBusyLabel.textContent = message || GLOBAL_SAVING_UI_MESSAGE;
  }
  if (globalBusyMessage) {
    globalBusyMessage.textContent = detail || GLOBAL_SAVING_UI_DETAIL;
  }
  if (globalBusyActions) {
    globalBusyActions.hidden = true;
  }
  if (globalBusyRetryButton) {
    globalBusyRetryButton.onclick = null;
  }
  if (globalBusyOverlay) {
    globalBusyOverlay.hidden = !isBusy;
    if (isBusy) {
      globalBusyOverlay.dataset.owner = "app";
    } else if (globalBusyOverlay.dataset.owner === "app") {
      delete globalBusyOverlay.dataset.owner;
    }
  }
  document.body.classList.toggle("app-is-busy", isBusy);
  document.body.setAttribute("aria-busy", isBusy ? "true" : "false");
  setBusyPageInert(isBusy);
  const shouldKeepLoginFocus = Boolean(
    isBusy &&
    state.admin?.enableLogin &&
    !state.admin?.authenticated &&
    state.activeMenu === "login"
  );
  if (isBusy && !shouldKeepLoginFocus) {
    globalBusyCard?.focus({ preventScroll: true });
  }
}

function beginSavingUi(message = GLOBAL_SAVING_UI_MESSAGE) {
  let released = false;
  savingUiLockCount += 1;
  applySavingUiState(message);
  return () => {
    if (released) {
      return;
    }
    released = true;
    savingUiLockCount = Math.max(0, savingUiLockCount - 1);
    applySavingUiState();
  };
}

function queuePendingSavingUiRelease(release) {
  if (typeof release !== "function") {
    return;
  }
  const entry = {
    release,
    timer: window.setTimeout(() => {
      const index = pendingSavingUiReleases.indexOf(entry);
      if (index >= 0) {
        pendingSavingUiReleases.splice(index, 1);
      }
      release();
    }, 5000),
  };
  pendingSavingUiReleases.push(entry);
}

function settlePendingSavingUiReleases() {
  if (!pendingSavingUiReleases.length) {
    return;
  }
  const releases = pendingSavingUiReleases.splice(0);
  releases.forEach((entry) => {
    window.clearTimeout(entry.timer);
    entry.release();
  });
}
function attachSearchClearButton(input, container) {
  if (!input || !container || container.querySelector(".search-clear-button")) {
    return;
  }

  const clearButton = document.createElement("button");
  clearButton.type = "button";
  clearButton.className = "search-clear-button";
  clearButton.setAttribute("aria-label", "Xóa nội dung");
  clearButton.innerHTML = "&times;";
  container.appendChild(clearButton);

  const refresh = () => {
    if (!input.isConnected) return;
    clearButton.hidden = !String(input.value || "").trim();
  };
  refresh.isConnected = () => input.isConnected;

  clearButton.addEventListener("mousedown", (event) => {
    event.preventDefault();
  });

  clearButton.addEventListener("click", (event) => {
    event.preventDefault();
    event.stopPropagation();
    input.value = "";
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.focus();
    refresh();
  });

  input.addEventListener("input", refresh);
  input.addEventListener("change", refresh);
  searchClearRefreshers.push(refresh);
  refresh();
}

// #Issue 174: Áp dụng nút xóa nhanh cho các ô nhập ở dạng list input
function setupListInputClearButtons(root = document) {
  if (!root || !root.querySelectorAll) {
    return;
  }
  root.querySelectorAll('input[list]:not([type="radio"]):not([type="checkbox"])').forEach((input) => {
    const existingBox = input.closest(".search-box, .input-clear-wrap");
    if (existingBox) {
      attachSearchClearButton(input, existingBox);
      return;
    }
    let wrap = input.parentElement;
    if (!wrap || !wrap.classList.contains("input-clear-wrap")) {
      wrap = document.createElement("div");
      wrap.className = "input-clear-wrap";
      input.parentNode.insertBefore(wrap, input);
      wrap.appendChild(input);
    }
    attachSearchClearButton(input, wrap);
  });
}

function setupSearchClearButtons() {
  document.querySelectorAll(".search-box input").forEach((input) => {
    attachSearchClearButton(input, input.closest(".search-box"));
  });
  attachSearchClearButton(floatingSearchInput, floatingSearchDock);
  // #Issue 174: Áp dụng cho các ô nhập ở dạng list input
  setupListInputClearButtons(document);
}

function refreshSearchClearButtons() {
  // #Issue 174: Tự động gắn nút xóa cho list input render động nếu có
  setupListInputClearButtons(document);
  for (let i = searchClearRefreshers.length - 1; i >= 0; i--) {
    const entry = searchClearRefreshers[i];
    if (typeof entry?.isConnected === "function" && !entry.isConnected()) {
      searchClearRefreshers.splice(i, 1);
    } else if (typeof entry === "function") {
      entry();
    }
  }
}

function parsePixelValue(value) {
  const parsed = Number.parseFloat(String(value || ""));
  return Number.isFinite(parsed) ? parsed : 0;
}

function getStickyTargetBottom(node) {
  if (!(node instanceof HTMLElement) || node.hidden) {
    return 0;
  }
  const computedStyle = window.getComputedStyle(node);
  if (computedStyle.display === "none") {
    return 0;
  }
  return parsePixelValue(computedStyle.top) + node.offsetHeight;
}

function updateStickyLayoutMetrics() {
  const rootStyle = document.documentElement?.style;
  if (!rootStyle) {
    return;
  }

  if (mobileQuery.matches) {
    rootStyle.removeProperty("--list-toolbar-top");
    rootStyle.removeProperty("--list-pagination-top");
    return;
  }

  const screenHeaderBar = document.getElementById("screenHeaderBar");
  const activeSection = document.querySelector(`[data-menu-section="${state.activeMenu}"]`);
  const activeToolbar = activeSection?.querySelector(".list-search-toolbar");
  const headerBottom = getStickyTargetBottom(screenHeaderBar);
  let stickyTop = headerBottom + parsePixelValue(getComputedStyle(document.documentElement).getPropertyValue("--list-toolbar-gap"));

  stickyTop = Math.max(stickyTop, getStickyTargetBottom(menuPanel) + 12);
  if (state.activeMenu === "inventory" && quickPanel && !quickPanel.hidden) {
    stickyTop = Math.max(stickyTop, getStickyTargetBottom(quickPanel) + 12);
  }

  const toolbarHeight = activeToolbar instanceof HTMLElement ? activeToolbar.offsetHeight : 0;
  rootStyle.setProperty("--list-toolbar-top", `${Math.round(stickyTop)}px`);
  rootStyle.setProperty("--list-pagination-top", `${Math.round(stickyTop + toolbarHeight + 8)}px`);
}

function scheduleStickyLayoutMetricsUpdate() {
  if (stickyLayoutUpdateFrame) {
    window.cancelAnimationFrame(stickyLayoutUpdateFrame);
  }
  stickyLayoutUpdateFrame = window.requestAnimationFrame(() => {
    stickyLayoutUpdateFrame = 0;
    updateStickyLayoutMetrics();
  });
}

function scheduleResponsivePaginationRender() {
  const viewportWidth = window.innerWidth;
  const viewportHeight = window.innerHeight;
  const widthChanged = Math.abs(viewportWidth - lastResponsiveViewportWidth) >= 1;
  const heightChanged = Math.abs(viewportHeight - lastResponsiveViewportHeight) >= 1;
  if (!widthChanged && !heightChanged) {
    return;
  }
  if (!widthChanged && hasInteractiveInputFocus()) {
    lastResponsiveViewportHeight = viewportHeight;
    deferredResponsivePaginationRender = true;
    return;
  }
  lastResponsiveViewportWidth = viewportWidth;
  lastResponsiveViewportHeight = viewportHeight;
  deferredResponsivePaginationRender = false;
  if (paginationResizeFrame) {
    window.cancelAnimationFrame(paginationResizeFrame);
  }
  paginationResizeFrame = window.requestAnimationFrame(() => {
    paginationResizeFrame = 0;
    if (window.__QLTPCHAY_APP_READY) {
      renderAll();
    }
  });
}

function flushDeferredResponsivePaginationRender() {
  if (!deferredResponsivePaginationRender) {
    return;
  }
  if (deferredResponsivePaginationRenderTimer) {
    window.clearTimeout(deferredResponsivePaginationRenderTimer);
  }
  deferredResponsivePaginationRenderTimer = window.setTimeout(() => {
    deferredResponsivePaginationRenderTimer = 0;
    if (!deferredResponsivePaginationRender || hasInteractiveInputFocus()) {
      return;
    }
    deferredResponsivePaginationRender = false;
    lastResponsiveViewportWidth = window.innerWidth;
    lastResponsiveViewportHeight = window.innerHeight;
    if (window.__QLTPCHAY_APP_READY) {
      renderAll();
    }
  }, 0);
}

function setupStickyLayoutMetricsObserver() {
  window.addEventListener("resize", scheduleStickyLayoutMetricsUpdate, { passive: true });
  window.addEventListener("resize", scheduleResponsivePaginationRender, { passive: true });
  document.addEventListener("focusout", flushDeferredResponsivePaginationRender, true);
  if (typeof ResizeObserver !== "function" || stickyLayoutResizeObserver) {
    return;
  }

  stickyLayoutResizeObserver = new ResizeObserver(() => {
    scheduleStickyLayoutMetricsUpdate();
  });

  [
    document.getElementById("screenHeaderBar"),
    menuPanel,
    quickPanel,
    ...document.querySelectorAll(".list-search-toolbar"),
  ]
    .filter((node) => node instanceof HTMLElement)
    .forEach((node) => stickyLayoutResizeObserver.observe(node));
}

function scrollElementIntoView(target, { behavior = mobileQuery.matches ? "auto" : "smooth", topMargin = 16 } = {}) {
  if (!(target instanceof HTMLElement)) {
    return;
  }
  const screenHeaderBar = document.getElementById("screenHeaderBar");
  const headerOffset = (screenHeaderBar?.offsetHeight || 0) + topMargin;
  const viewportHeight = window.innerHeight || document.documentElement.clientHeight || 0;
  const documentHeight = Math.max(
    document.body?.scrollHeight || 0,
    document.documentElement?.scrollHeight || 0
  );
  const targetTop = Math.max(window.scrollY + target.getBoundingClientRect().top - headerOffset, 0);
  const maxScrollTop = Math.max(documentHeight - viewportHeight, 0);
  window.scrollTo({
    top: Math.min(targetTop, maxScrollTop),
    behavior,
  });
}

function scheduleScrollToTarget(targetOrResolver, options = {}) {
  const { delayMs = 30, ...scrollOptions } = options;
  window.setTimeout(() => {
    const target = typeof targetOrResolver === "function"
      ? targetOrResolver()
      : targetOrResolver;
    scrollElementIntoView(target, scrollOptions);
  }, delayMs);
}

function renderCreateOrderEntryState() {
  getSalesUi().renderCreateOrderEntryState();
}

function renderQuickSalePanel() {
  getSalesUi().renderQuickSalePanel();
}

function scrollToCreateOrderTop({ focusCustomer = false } = {}) {
  if (state.activeMenu !== "create-order") {
    switchMenu("create-order");
  }
  window.setTimeout(() => {
    createOrderPanel?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (focusCustomer) {
      customerLookupInput?.focus();
      customerLookupInput?.select();
    }
  }, 30);
}

function focusCreateOrderSelection() {
  window.setTimeout(() => {
    salesSearchToolbar?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (mobileQuery.matches) {
      setFloatingSearchExpanded(true, { focus: true });
    } else {
      salesSearchInput?.focus();
      salesSearchInput?.select();
    }
  }, 40);
}

function focusActiveCartPanel() {
  if (state.activeMenu !== "create-order") {
    switchMenu("create-order");
  }
  scheduleScrollToTarget(activeCartPanel, { delayMs: 40 });
}

function renderPurchaseEntryState() {
  getPurchasesUi().renderPurchaseEntryState();
}

function renderQuickPurchasePanel() {
  getPurchasesUi().renderQuickPurchasePanel();
}

function focusPurchaseSuggestions() {
  if (state.activeMenu !== "purchases") {
    switchMenu("purchases");
  }
  window.setTimeout(() => {
    purchaseSuggestionToolbar?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (mobileQuery.matches) {
      setFloatingSearchExpanded(true, { focus: true });
    } else {
      purchaseSearchInput?.focus();
      purchaseSearchInput?.select();
    }
  }, 40);
}

function focusPurchaseOrders() {
  if (state.activeMenu !== "purchases") {
    switchMenu("purchases");
  }
  window.setTimeout(() => {
    purchaseOrdersCard?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, 40);
}

function focusPurchasePanel() {
  if (state.activeMenu !== "purchases") {
    switchMenu("purchases");
  }
  scheduleScrollToTarget(purchasePanel, { delayMs: 40 });
}

function focusInventoryHistorySection() {
  if (state.activeMenu !== "inventory") {
    switchMenu("inventory");
  }
  scheduleScrollToTarget(inventoryHistorySection, { delayMs: 40 });
}

function focusInventoryReceiptSection() {
  state.inventoryTab = "adjustment";
  state.inventoryReceiptDraft.collapsed = false;
  if (state.activeMenu !== "inventory") {
    switchMenu("inventory");
  }
  getInventoryUi().renderInventoryTabs();
  renderInventoryReceiptSection();
  scheduleScrollToTarget(inventoryReceiptSection);
}

function focusOrderQueueItem(cartId) {
  if (state.activeMenu !== "orders") {
    switchMenu("orders");
  }
  scheduleScrollToTarget(() => Array.from(cartQueueList?.querySelectorAll(".cart-queue-item") || []).find((item) => (
    Array.from(item.querySelectorAll("[data-cart-id]")).some((button) => button.dataset.cartId === String(cartId))
  )));
}

function focusOrderDetailPanel() {
  if (state.activeMenu !== "orders") {
    switchMenu("orders");
  }
  scheduleScrollToTarget(orderDetailPanel, { delayMs: 40 });
}

function focusCustomerDetailPanel() {
  if (state.activeMenu !== "customers") {
    switchMenu("customers");
  }
  scheduleScrollToTarget(customerDetailPanel, { delayMs: 40 });
}

function focusSupplierDetailPanel() {
  if (state.activeMenu !== "suppliers") {
    switchMenu("suppliers");
  }
  scheduleScrollToTarget(supplierDetailPanel, { delayMs: 40 });
}

function getProductsUi() {
  if (!productsUi) {
    productsUi = createProductsUi({
      state,
      dom: {
        mobileQuery,
        productsSection,
        productFormSection,
        productFormWrap,
        productFormToggleButton,
        productHistorySection,
        productHistoryWrap,
        productHistoryToggleButton,
        productManageList,
        productHistoryList,
      },
      formatQuantity,
      formatCurrency,
      formatDate,
      escapeHtml,
      getPriceWarningAlerts,
      renderPriceWarningMarkup,
      isSearchResultMode,
      paginateItems,
      renderPagination,
    });
  }
  return productsUi;
}

function getInventoryUi() {
  if (!inventoryUi) {
    inventoryUi = createInventoryUi({
      state,
      dom: {
        quickPanel,
        noteInput,
        summaryCards,
        productGrid,
        transactionList,
        inventoryHistorySection,
        inventoryHistoryWrap,
        inventoryHistoryToggleButton,
        inventoryHistoryShortcutButton,
        productMovementProductInput,
        productMovementFromDateInput,
        productMovementToDateInput,
        productMovementTypeSelect,
        productMovementSortSelect,
        productMovementKeywordInput,
        productMovementSummaryCards,
        productMovementStatus,
        productMovementMeta,
        productMovementList,
        productMovementCreateReceiptButton,
        inventoryTabBar,
        inventoryListPanel,
        expiringBatchesSection,
        expiringBatchesDaysInput,
        expiringBatchesToggleButton,
        expiringBatchesBody,
        stocktakeSection,
        stocktakeToggleButton,
        stocktakeBody,
        stocktakeItemsList,
      },
      formatQuantity,
      formatCurrency,
      formatDate,
      escapeHtml,
      getPriceWarningAlerts,
      renderPriceWarningMarkup,
      mobileQuery,
      getPendingDemandByProductId,
      getDraftDemandByProductId,
      getCommittedDemandByProductId,
      getPendingCartCountByProductId,
      getDraftCartCountByProductId,
      getCommittedCartCountByProductId,
      getIncomingPurchaseByProductId,
      getOpenPurchaseCountByProductId,
      getPendingCartsForProduct,
      getDraftCartsForProduct,
      getCommittedCartsForProduct,
      getOpenPurchasesForProduct,
      getInventoryProductSignals,
      getInventoryAdjustmentReason,
      canAdjustInventoryDirectly,
      isSearchResultMode,
      paginateItems,
      renderPagination,
    });
  }
  return inventoryUi;
}

function getSalesDomainHelpers() {
  if (!salesDomainHelpers) {
    salesDomainHelpers = createSalesDomainHelpers({
      state,
      mobileQuery,
      customerLookupInput,
      salesSearchInput,
      purchaseSearchInput,
      writeStorage,
      storageKeys: STORAGE_KEYS,
      normalizeText,
      nowIso,
      createId,
      renderProducts,
      renderSalesProductList,
      focusCreateOrderSelection,
      focusActiveCartPanel,
      focusOrderQueueItem,
      focusOrderDetailPanel,
      focusPurchaseOrders,
      switchMenu,
      showToast,
      saveAndRenderAll,
      getProductById,
      getOpenPurchasesForProduct,
    });
  }
  return salesDomainHelpers;
}

function getPurchasesDomainHelpers() {
  if (!purchasesDomainHelpers) {
    purchasesDomainHelpers = createPurchasesDomainHelpers({
      state,
      mobileQuery,
      purchaseSupplierInput,
      purchaseNoteInput,
      purchaseSearchInput,
      writeStorage,
      storageKeys: STORAGE_KEYS,
      nowIso,
      createId,
      getProductById,
      renderProducts,
      focusPurchasePanel,
      focusPurchaseOrders,
      switchMenu,
      showToast,
      saveAndRenderAll,
      normalizeText,
    });
  }
  return purchasesDomainHelpers;
}

function getInventoryDomainHelpers() {
  if (!inventoryDomainHelpers) {
    inventoryDomainHelpers = createInventoryDomainHelpers({
      state,
      formatQuantity,
    });
  }
  return inventoryDomainHelpers;
}

function getSyncRuntimeHelpers() {
  if (!syncRuntimeHelpers) {
    syncRuntimeHelpers = createSyncRuntimeHelpers({
      state,
      storageKeys: STORAGE_KEYS,
      legacyStorageKeys: LEGACY_STORAGE_KEYS,
      syncCollectionKeys: SYNC_COLLECTION_KEYS,
      readStorage,
      writeStorage,
      apiRequest,
      refreshData,
      syncSalesState,
      showToast,
      normalizeRuntimeVersion,
      normalizeAppInfo,
      getLatestSyncUpdatedAt: () => latestSyncUpdatedAt,
      setLatestSyncUpdatedAt: (value) => { latestSyncUpdatedAt = value; },
      getLatestRuntimeVersion: () => latestRuntimeVersion,
      setLatestRuntimeVersion: (value) => { latestRuntimeVersion = value; },
      currentAppInfo,
      getIsRefreshingState: () => isRefreshingState,
      getAutoRefreshInFlight: () => autoRefreshInFlight,
      setAutoRefreshInFlight: (value) => { autoRefreshInFlight = value; },
      getPersistScheduled: () => persistScheduled,
      setPersistScheduled: (value) => { persistScheduled = value; },
      pendingPersistCollections,
      setAutoRefreshTimer: (value) => { autoRefreshTimer = value; },
      getAutoRefreshTimer: () => autoRefreshTimer,
      autoRefreshIntervalMs: AUTO_REFRESH_INTERVAL_MS,
      beginSavingUi,
      isSyncDebugEnabled: () => Boolean(state.debug?.syncState),
      logSyncDebug: (message, details = null) => {
        if (!state.debug?.syncState) {
          return;
        }
        if (details === null) {
          console.debug(`[sync-debug] ${message}`);
          return;
        }
        console.debug(`[sync-debug] ${message}`, details);
      },
    });
  }
  return syncRuntimeHelpers;
}

function getEntityProductMutationHelpers() {
  if (!entityProductMutationHelpers) {
    entityProductMutationHelpers = createEntityProductMutationHelpers({
      state,
      nowIso,
      createId,
      normalizeText,
      saveAndRenderAll,
      decorateCart,
      getActiveCustomers,
      getActiveSuppliers,
      customerLookupInput,
      purchaseSupplierInput,
    });
  }
  return entityProductMutationHelpers;
}

function getNavigationRuntimeHelpers() {
  if (!navigationRuntimeHelpers) {
    navigationRuntimeHelpers = createNavigationRuntimeHelpers({
      state,
      screenHelp: SCREEN_HELP,
      floatingSearchConfig: FLOATING_SEARCH_CONFIG,
      dom: {
        menuPanel,
        floatingSearchDock,
        screenToolbox,
        mobileQuery,
        floatingSearchInput,
      },
      writeStorage,
      storageKeys: STORAGE_KEYS,
      renderMenu,
      renderViewSections,
      renderScreenHeader,
      renderScreenToolbox,
      renderFloatingSearchDock,
      renderHelpModal,
      refreshSearchClearButtons,
      clearPendingPurchaseSupplierFlow,
    });
  }
  return navigationRuntimeHelpers;
}

function getSalesUi() {
  if (!salesUi) {
    salesUi = createSalesUi({
      state,
      dom: {
        createOrderSection,
        createOrderCustomerCard,
        openCartButton,
        quickSalePanel,
        activeCartPanel,
        orderDetailPanel,
        salesProductList,
        selectedCartSection,
        selectedCartToggleButton,
        selectedCartSummaryNote,
        selectedCartWrap,
        cartItemsList,
        cartQueueList,
        draftCartBadge,
      },
      formatQuantity,
      formatCurrency,
      formatDate,
      escapeHtml,
      getPriceWarningAlerts,
      renderPriceWarningMarkup,
      mobileQuery,
      getActiveCart,
      getPendingMergeCommittedCarts,
      getProductById,
      getCustomerByName: (customerName) => state.customers.find((customer) => normalizeText(customer.name) === normalizeText(customerName)) || null,
      canDeleteCart,
      canMergeCart,
      canEditCartNote,
      canEditCartDiscount,
      getCartCostWarning,
      getPendingCartMergePreview,
      getVisibleOrders,
      getCustomerReturnEditorMarkup: (cart) => buildCustomerReturnEditorMarkup(cart),
      getLatestDocumentCancelRequest: (documentType, documentId) => getLatestDocumentCancelRequest(documentType, documentId),
      getPendingDocumentCancelRequest: (documentType, documentId) => getPendingDocumentCancelRequest(documentType, documentId),
      canApproveDocumentCancelRequests,
      isSearchResultMode,
      paginateItems,
      renderPagination,
    });
  }
  return salesUi;
}

function getBulkOrdersUi() {
  if (!bulkOrdersUi) {
    bulkOrdersUi = createBulkOrdersUi({
      state,
      dom: {
        bulkCustomerLookupInput,
        bulkOrderSearchInput,
        bulkOrderSummaryBar,
        bulkOrderPermissionNotice,
        bulkOrderRequestsPanel,
        bulkOrderResultSummary,
        bulkOrderList,
        bulkOrderSaveDraftButton,
        bulkOrderCommitValidButton,
        bulkItemPickerModal,
        bulkItemPickerSearchInput,
        bulkItemPickerList,
      },
      escapeHtml,
      formatCurrency,
      formatQuantity,
      getPriceWarningAlerts,
      renderPriceWarningMarkup,
      normalizeText,
      getCustomerDraftHint: (entry) => bulkOrderUiHelpers.getCustomerDraftHint(entry),
      getCanCreateBulkDraft: () => bulkOrderUiHelpers.getCanCreateBulkDraft(),
      getCanCommitBulkOrders: () => bulkOrderUiHelpers.getCanCommitBulkOrders(),
      getCanManageBulkOrderRequests: () => bulkOrderUiHelpers.getCanManageBulkOrderRequests(),
      getRequiresBulkOrderApproval: () => bulkOrderUiHelpers.getRequiresBulkOrderApproval(),
    });
  }
  return bulkOrdersUi;
}

function getPurchasesUi() {
  if (!purchasesUi) {
    purchasesUi = createPurchasesUi({
      state,
      dom: {
        purchasesSection,
        purchaseCustomerCard,
        quickPurchasePanel,
        createPurchaseDraftButton,
        purchaseSupplierMenuButton,
        togglePurchasePanelButton,
        purchasePanel,
        purchaseSuggestionList,
        purchaseOrderList,
      },
      formatQuantity,
      formatCurrency,
      formatDate,
      escapeHtml,
      normalizeText,
      getActiveSuppliers,
      getPriceWarningAlerts,
      renderPriceWarningMarkup,
      mobileQuery,
      getActivePurchase,
      getProductById,
      getSupplierByName: (supplierName) => state.suppliers.find((supplier) => normalizeText(supplier.name) === normalizeText(supplierName)) || null,
      canEditPurchase,
      canEditPurchaseNote,
      canMergePurchase,
      getPendingPurchaseMergePreview,
      canEditPurchaseExpiryMetadata,
      canEditPurchaseDiscount,
      canEditPurchaseSupplier,
      hasPurchaseSupplier,
      canReceivePurchase,
      canDeletePurchase,
      canCancelPurchase,
      canMarkPurchasePaid,
      isLockedPurchase,
      isRepairableInvalidPurchase,
      isPurchaseStructureLockedByProcurementBatch,
      canManageProcurementBatchStructure,
      isProcurementBatchModeActive,
      getPurchaseSuggestions,
      getVisiblePurchases,
      getOpenPurchaseSupplierConflictInsight,
      resolvePurchaseItemExpiryMeta,
      getSupplierReturnEditorMarkup: (purchase) => buildSupplierReturnEditorMarkup(purchase),
      getLatestDocumentCancelRequest: (documentType, documentId) => getLatestDocumentCancelRequest(documentType, documentId),
      getPendingDocumentCancelRequest: (documentType, documentId) => getPendingDocumentCancelRequest(documentType, documentId),
      canApproveDocumentCancelRequests,
      isSearchResultMode,
      paginateItems,
      renderPagination,
    });
  }
  return purchasesUi;
}

function getEntitiesUi() {
  if (!entitiesUi) {
    entitiesUi = createEntitiesUi({
      state,
      dom: {
        customerFormSection,
        customerFormWrap,
        customerFormToggleButton,
        supplierFormSection,
        supplierFormWrap,
        supplierFormToggleButton,
        customerDetailPanel,
        customerList,
        supplierDetailPanel,
        supplierList,
        deletedCustomerList,
        deletedSupplierList,
      },
      formatDate,
      escapeHtml,
      normalizeText,
      mobileQuery,
      getActiveCustomers,
      getActiveSuppliers,
      getVisibleCustomers,
      getVisibleSuppliers,
      getDeletedCustomers,
      getDeletedSuppliers,
      getCustomerDeleteImpact,
      getSupplierDeleteImpact,
      isSearchResultMode,
      paginateItems,
      renderPagination,
    });
  }
  return entitiesUi;
}

function getPaymentsUi() {
  if (!paymentsUi) {
    paymentsUi = createPaymentsUi({
      state,
      dom: {
        paymentsSection,
        paymentTabBar,
        paymentsSearchInput,
        paymentFilterSelect,
        paymentMethodFilter,
        paymentDateFrom,
        paymentDateTo,
        paymentDebtsToggleButton,
        paymentDebtsSummaryText,
        paymentDebtsBody,
        paymentSummaryCards,
        paymentDetailPanel,
        paymentDocumentList,
      },
      escapeHtml,
      formatCurrency,
      formatDate,
      formatDateOnly,
      paginateItems,
      renderPagination,
      mobileQuery,
    });
  }
  return paymentsUi;
}

function getReportsAdminUi() {
  if (!reportsAdminUi) {
    reportsAdminUi = createReportsAdminUi({
      state,
      dom: {
        reportsSection,
        reportFiltersSection,
        reportFiltersWrap,
        reportFiltersToggleButton,
        reportMonthInput,
        reportStartDateInput,
        reportEndDateInput,
        reportRangeSelect,
        reportSummaryCards,
        reportNetProfitSummary,
        expenseDateInput,
        reportExpenseList,
        reportMonthTrend,
        forecastList,
        reportProductActivity,
        reportReceiptHistorySection,
        reportReceiptSearchInput,
        reportReceiptReferenceOptions,
        reportReceiptHistoryList,
        adminLoginPanel,
        adminModulePanel,
        adminSessionHeader,
        adminUsernameInput,
        adminPasswordInput,
        adminQuickUserSelect,
        adminSessionUserLabel,
        adminSwitchUserSelect,
        adminLogoutButton,
        adminTestMailStatus,
        adminLegacyAuditRefreshButton,
        adminLegacyApplySafeFixesButton,
        adminLegacyAuditSummary,
        adminLegacySafeFixList,
        adminLegacyManualReviewList,
      },
      escapeHtml,
      formatCurrency,
      formatQuantity,
      formatDate,
      formatMonthLabel,
      formatDateOnly,
      paginateItems,
      renderPagination,
      mobileQuery,
    });
  }
  return reportsAdminUi;
}

function renderProductSections() {
  getProductsUi().renderProductSections();
}

function openProductFormSection({ focus = false } = {}) {
  state.productFormCollapsed = false;
  renderProductSections();
  window.setTimeout(() => {
    productFormSection?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (focus) {
      productForm?.elements?.namedItem("name")?.focus();
    }
  }, 30);
}

function openProductHistorySection() {
  state.productHistoryCollapsed = false;
  renderProductSections();
  window.setTimeout(() => {
    productHistorySection?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, 30);
}

async function refreshProductMovementHistory({ sessionActivity = "active" } = {}) {
  const historyState = state.productMovementHistory;
  if (!historyState.productId) {
    historyState.loading = false;
    historyState.error = "";
    historyState.data = null;
    renderProductMovementScreen();
    return null;
  }

  historyState.loading = true;
  historyState.error = "";
  renderProductMovementScreen();
  try {
    const params = new URLSearchParams({
      product_id: String(historyState.productId),
      movement_type: historyState.movementType || "all",
      keyword: historyState.keyword || "",
    });
    if (historyState.fromDate) {
      params.set("from_date", historyState.fromDate);
    }
    if (historyState.toDate) {
      params.set("to_date", historyState.toDate);
    }
    const payload = await apiRequest(`/api/product-movements?${params.toString()}`, { sessionActivity });
    historyState.data = payload;
    historyState.error = "";
    if (payload?.product?.name) {
      historyState.productText = payload.product.name;
    }
    return payload;
  } catch (error) {
    historyState.data = null;
    historyState.error = error.message;
    throw error;
  } finally {
    historyState.loading = false;
    renderProductMovementScreen();
  }
}

async function submitProductMovementFilters() {
  const historyState = state.productMovementHistory;
  const product = resolveProductFromText(productMovementProductInput?.value || historyState.productText || "");
  historyState.productId = Number(product.id);
  historyState.productText = product.name;
  historyState.fromDate = String(productMovementFromDateInput?.value || "").trim();
  historyState.toDate = String(productMovementToDateInput?.value || "").trim();
  historyState.movementType = String(productMovementTypeSelect?.value || "all").trim() || "all";
  historyState.sortOrder = String(productMovementSortSelect?.value || "desc").trim() || "desc";
  historyState.keyword = String(productMovementKeywordInput?.value || "").trim();
  await refreshProductMovementHistory();
}

async function resetProductMovementFilters() {
  state.productMovementHistory.fromDate = "";
  state.productMovementHistory.toDate = new Date().toISOString().slice(0, 10);
  state.productMovementHistory.movementType = "all";
  state.productMovementHistory.sortOrder = "desc";
  state.productMovementHistory.keyword = "";
  await refreshProductMovementHistory();
}

async function openProductMovementHistory(productId = null) {
  const historyState = state.productMovementHistory;
  if (productId !== null && productId !== undefined && productId !== "") {
    const product = getProductById(productId);
    if (!product) {
      throw new Error("Không tìm thấy sản phẩm.");
    }
    historyState.productId = Number(product.id);
    historyState.productText = product.name;
  }
  if (!historyState.toDate) {
    historyState.toDate = new Date().toISOString().slice(0, 10);
  }
  switchMenu("product-movements");
  renderProductMovementScreen();
  if (!historyState.productId) {
    return;
  }
  await refreshProductMovementHistory();
}

function renderReportSections() {
  getReportsAdminUi().renderReportSections();
}

function renderEntityForms() {
  getEntitiesUi().renderEntityForms();
}

function openCustomerForm({ focus = false } = {}) {
  state.customerFormCollapsed = false;
  renderEntityForms();
  window.setTimeout(() => {
    customerFormSection?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (focus) {
      customerNameInput?.focus();
    }
  }, 30);
}

function openSupplierForm({ focus = false } = {}) {
  state.supplierFormCollapsed = false;
  renderEntityForms();
  window.setTimeout(() => {
    supplierFormSection?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (focus) {
      supplierNameInput?.focus();
    }
  }, 30);
}

function clearPendingPurchaseSupplierFlow() {
  state.pendingPurchaseSupplierFlow = false;
  state.pendingPurchaseSupplierName = "";
  clearPendingProcurementSupplierFlow();
}

function fillSupplierForm(supplier = {}) {
  supplierNameInput.value = supplier.name || "";
  supplierPhoneInput.value = supplier.phone || "";
  supplierAddressInput.value = supplier.address || "";
  supplierNoteInput.value = supplier.note || "";
}

function beginSupplierCreateFromPurchase() {
  const rawPendingName = purchaseSupplierInput?.value?.trim() || "";
  const pendingName = rawPendingName === "__new__" ? "" : rawPendingName;
  const existingSupplier = pendingName
    ? getActiveSuppliers().find((supplier) => normalizeText(supplier.name) === normalizeText(pendingName))
    : null;
  const activeDraftPurchase = state.purchases.find(
    (purchase) => purchase.id === state.activePurchaseId && String(purchase.status || "").trim() === "draft"
  ) || null;
  const activeDraftSupplierName = String(activeDraftPurchase?.supplierName || "").trim();
  state.pendingPurchaseSupplierFlow = true;
  state.pendingPurchaseSupplierName = existingSupplier?.name || pendingName;
  state.supplierSearchTerm = "";
  state.pagination.suppliers = 1;
  switchMenu("suppliers");
  supplierForm?.reset();
  renderSuppliers();
  if (
    existingSupplier &&
    activeDraftSupplierName &&
    normalizeText(existingSupplier.name) === normalizeText(activeDraftSupplierName)
  ) {
    state.editingSupplierFormId = null;
    state.supplierFormCollapsed = true;
    renderEntityForms();
    showToast("Đã mở danh sách nhà cung cấp. Chọn NCC khác bằng nút Dùng cho phiếu nhập.");
    return;
  }
  if (existingSupplier) {
    state.editingSupplierFormId = existingSupplier.id;
    fillSupplierForm(existingSupplier);
    openSupplierForm({ focus: true });
    showToast("Nhà cung cấp đã có sẵn. App mở chế độ sửa để cập nhật rồi quay lại phiếu nhập.");
    return;
  }
  state.editingSupplierFormId = null;
  supplierNameInput.value = pendingName;
  openSupplierForm({ focus: true });
}

function openReportFilters({ focus = false } = {}) {
  state.reportFiltersCollapsed = false;
  renderReportSections();
  window.setTimeout(() => {
    reportFiltersSection?.scrollIntoView({ behavior: "smooth", block: "start" });
    if (focus) {
      reportMonthInput?.focus();
    }
  }, 30);
}

function focusReportSection(kind) {
  const targets = {
    summary: reportSummaryCards,
    trend: reportTrendSection,
    forecast: reportForecastSection,
    audit: reportReceiptHistorySection,
  };
  const target = targets[kind] || reportSummaryCards;
  window.setTimeout(() => {
    if (!target) {
      return;
    }
    const screenHeaderBar = document.getElementById("screenHeaderBar");
    const headerOffset = (screenHeaderBar?.offsetHeight || 0) + 16;
    const nextTop = Math.max(window.scrollY + target.getBoundingClientRect().top - headerOffset, 0);
    window.scrollTo({
      top: nextTop,
      behavior: mobileQuery.matches ? "auto" : "smooth",
    });
  }, 30);
}

async function openInventoryHistoryDocument(documentType, documentCode) {
  const cleanType = String(documentType || "").trim();
  const cleanCode = String(documentCode || "").trim();
  if (!cleanCode) {
    throw new Error("Không tìm thấy mã chứng từ để mở.");
  }

  if (cleanType === "order") {
    const cart = state.carts.find((entry) => String(entry.orderCode || "").trim() === cleanCode);
    if (!cart) {
      throw new Error(`Không tìm thấy đơn ${cleanCode}.`);
    }
    state.showArchivedCarts = true;
    state.showPaidOrders = true;
    state.orderFilterCustomerId = "";
    state.orderSearchTerm = cleanCode;
    state.pagination.orders = 1;
    state.expandedOrderId = cart.id;
    state.orderDetailItemsCollapsed = true;
    if (orderSearchInput) {
      orderSearchInput.value = cleanCode;
    }
    switchMenu("orders");
    renderCartQueue();
    focusOrderDetailPanel();
    return;
  }

  if (cleanType === "purchase") {
    const purchase = state.purchases.find((entry) => String(entry.receiptCode || entry.receipt_code || "").trim() === cleanCode);
    if (!purchase) {
      throw new Error(`Không tìm thấy phiếu ${cleanCode}.`);
    }
    state.activePurchaseId = purchase.id;
    state.showPaidPurchases = true;
    state.purchaseSearchTerm = cleanCode;
    state.purchasePanelCollapsed = false;
    state.purchaseDetailExpanded = true;
    state.selectedPurchaseItemsCollapsed = false;
    state.pagination.purchaseOrders = 1;
    if (purchaseSupplierInput) {
      purchaseSupplierInput.value = purchase.supplierName || "";
    }
    if (purchaseNoteInput) {
      purchaseNoteInput.value = purchase.note || "";
    }
    if (purchaseSearchInput) {
      purchaseSearchInput.value = cleanCode;
    }
    switchMenu("purchases");
    renderPurchasePanel();
    renderPurchaseSuggestions();
    renderPurchaseOrders();
    focusPurchasePanel();
    return;
  }

  if (["inventory_adjustment", "customer_return", "supplier_return"].includes(cleanType)) {
    state.reportReceiptSearchTerm = cleanCode;
    state.pagination.reportReceipts = 1;
    switchMenu("reports");
    await refreshReportData();
    renderReports();
    focusReportSection("audit");
    return;
  }

  throw new Error(`Chưa hỗ trợ mở chứng từ ${cleanCode}.`);
}

function getCurrentScreenHelp() {
  return getNavigationRuntimeHelpers().getCurrentScreenHelp();
}

function getFloatingSearchConfig(menu = state.activeMenu) {
  return getNavigationRuntimeHelpers().getFloatingSearchConfig(menu);
}

function getFloatingSearchSourceInput(menu = state.activeMenu) {
  return getNavigationRuntimeHelpers().getFloatingSearchSourceInput(menu);
}

function getFloatingSearchSourceShell(menu = state.activeMenu) {
  return getNavigationRuntimeHelpers().getFloatingSearchSourceShell(menu);
}

function hasCompleteReportDateFilter() {
  return Boolean(state.reportStartDate && state.reportEndDate);
}

function getReportReceiptHistoryWindow() {
  if (hasCompleteReportDateFilter()) {
    return {
      startDateTime: `${state.reportStartDate}T00:00:00`,
      endDateTime: `${state.reportEndDate}T23:59:59`,
    };
  }
  const focusMonth = String(state.reportFocusMonth || new Date().toISOString().slice(0, 7)).trim();
  const match = focusMonth.match(/^(\d{4})-(\d{2})$/);
  if (!match) {
    return { startDateTime: "", endDateTime: "" };
  }
  const year = Number(match[1]);
  const monthIndex = Number(match[2]);
  const lastDay = new Date(year, monthIndex, 0).getDate();
  return {
    startDateTime: `${focusMonth}-01T00:00:00`,
    endDateTime: `${focusMonth}-${String(lastDay).padStart(2, "0")}T23:59:59`,
  };
}

function buildReceiptHistoryParams() {
  const receiptHistoryParams = new URLSearchParams({ limit: "200" });
  const receiptHistoryWindow = getReportReceiptHistoryWindow();
  if (receiptHistoryWindow.startDateTime) {
    receiptHistoryParams.set("start_date", receiptHistoryWindow.startDateTime);
  }
  if (receiptHistoryWindow.endDateTime) {
    receiptHistoryParams.set("end_date", receiptHistoryWindow.endDateTime);
  }
  return receiptHistoryParams;
}

function getSearchTermForKey(key) {
  const value = {
    inventory: state.searchTerm,
    productManage: state.productManageSearchTerm,
    salesProducts: state.salesSearchTerm,
    orders: state.orderSearchTerm,
    customers: state.customerSearchTerm,
    purchaseSuggestions: state.purchaseSearchTerm,
    purchaseOrders: state.purchaseSearchTerm,
    suppliers: state.supplierSearchTerm,
    reportProducts: "",
    reportForecast: "",
    reportReceipts: "",
  }[key];
  return String(value || "").trim();
}

function isSearchResultMode(key) {
  return mobileQuery.matches && Boolean(getSearchTermForKey(key));
}

function normalizePositiveInteger(value, fallback = 10) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed <= 0) {
    return fallback;
  }
  return Math.round(parsed);
}

function getPaginationGroup(key) {
  return PAGINATION_GROUP_MAP[key] || "items";
}

function getPaginationContainer(key) {
  return {
    inventory: productGrid,
    productManage: productManageList,
    salesProducts: salesProductList,
    orders: cartQueueList,
    customers: customerList,
    purchaseSuggestions: purchaseSuggestionList,
    purchaseOrders: purchaseOrderList,
    suppliers: supplierList,
    reportProducts: reportProductActivity,
    reportForecast: forecastList,
    reportReceipts: reportReceiptHistoryList,
    deletedProducts: deletedProductList,
    deletedCustomers: deletedCustomerList,
    deletedSuppliers: deletedSupplierList,
  }[key] || null;
}

function getPaginationBaseSize(group) {
  if (group === "documents") {
    return normalizePositiveInteger(state.paginationConfig.documentsPerPage, 10);
  }
  return normalizePositiveInteger(state.paginationConfig.itemsPerPage, 10);
}

function getPaginationContainerArea(key) {
  const rect = getPaginationContainer(key)?.getBoundingClientRect?.();
  const width = Number(rect?.width || 0);
  const height = Number(rect?.height || 0);
  if (width > 0 && height > 0) {
    return width * height;
  }
  return Math.max(1, Number(window.innerWidth || 0)) * Math.max(1, Number(window.innerHeight || 0));
}

function getPaginationDeviceBucket(key) {
  if (mobileQuery.matches) {
    return "mobile";
  }
  const viewportWidth = Number(window.innerWidth || 0);
  const containerArea = getPaginationContainerArea(key);
  if (viewportWidth >= 1101 || (viewportWidth >= 980 && containerArea >= 950000)) {
    return "desktop";
  }
  return "tablet";
}

function snapPaginationSizeOption(value) {
  const normalized = normalizePositiveInteger(value, PAGINATION_PAGE_SIZE_OPTIONS[0]);
  return PAGINATION_PAGE_SIZE_OPTIONS.reduce((closest, option) => (
    Math.abs(option - normalized) < Math.abs(closest - normalized) ? option : closest
  ), PAGINATION_PAGE_SIZE_OPTIONS[0]);
}

function getResponsiveDefaultPageSize(key) {
  const group = getPaginationGroup(key);
  const baseSize = getPaginationBaseSize(group);
  const deviceBucket = getPaginationDeviceBucket(key);
  if (deviceBucket === "mobile") {
    return baseSize;
  }
  const multiplier = deviceBucket === "desktop" ? 10 : 2.5;
  return snapPaginationSizeOption(baseSize * multiplier);
}

function getPageSizeOverride(group) {
  const override = normalizePositiveInteger(state.paginationOverrides[group], 0);
  if (!PAGINATION_PAGE_SIZE_OPTIONS.includes(override)) {
    return null;
  }
  return override;
}

function getPageSize(key) {
  const group = getPaginationGroup(key);
  const override = mobileQuery.matches ? null : getPageSizeOverride(group);
  return override || getResponsiveDefaultPageSize(key);
}

function paginateItems(items, key) {
  const pageSize = getPageSize(key);
  const totalPages = Math.max(1, Math.ceil(items.length / pageSize));
  const currentPage = Math.min(Math.max(1, Number(state.pagination[key] || 1)), totalPages);
  state.pagination[key] = currentPage;
  const start = (currentPage - 1) * pageSize;
  return {
    items: items.slice(start, start + pageSize),
    page: currentPage,
    pageSize,
    totalPages,
    totalItems: items.length,
  };
}

function setPaginationPageForItem(key, items, itemId, getItemId = (item) => item?.id) {
  const pageSize = getPageSize(key);
  const targetIndex = items.findIndex((item) => String(getItemId(item) || "") === String(itemId || ""));
  if (targetIndex < 0) {
    return false;
  }
  state.pagination[key] = Math.max(1, Math.floor(targetIndex / pageSize) + 1);
  return true;
}

function shouldShowPaginationSizePicker(key) {
  return !mobileQuery.matches && Boolean(PAGINATION_GROUP_MAP[key]);
}

function renderPagination(key, pageData, options = {}) {
  const pageSize = getPageSize(key);
  const showPageSizePicker = shouldShowPaginationSizePicker(key);
  const force = Boolean(options.force);
  const extraControls = String(options.extraControls || "");
  if (!force && pageData.totalItems <= pageSize && (!showPageSizePicker || pageData.totalItems <= PAGINATION_PAGE_SIZE_OPTIONS[0])) {
    return "";
  }

  const group = getPaginationGroup(key);
  const pageSizePicker = showPageSizePicker ? `
      <label class="pagination-size-picker">
        <span>Hiện</span>
        <select data-page-size-group="${group}" aria-label="Số mục mỗi trang">
          ${PAGINATION_PAGE_SIZE_OPTIONS.map((option) => `<option value="${option}" ${pageSize === option ? "selected" : ""}>${option}</option>`).join("")}
        </select>
        <span>/ trang</span>
      </label>
    ` : "";
  return `
    <div class="pagination-bar ${isSearchResultMode(key) ? "is-search-pagination" : ""}">
      <div class="pagination-nav">
        <button type="button" class="ghost-button compact-button" data-page-key="${key}" data-page-action="prev" ${pageData.page <= 1 ? "disabled" : ""}>← Trước</button>
        <span class="pagination-status">Trang ${pageData.page}/${pageData.totalPages} • ${pageData.totalItems} mục</span>
        <button type="button" class="ghost-button compact-button" data-page-key="${key}" data-page-action="next" ${pageData.page >= pageData.totalPages ? "disabled" : ""}>Sau →</button>
      </div>
      ${extraControls}
      ${pageSizePicker}
    </div>
  `;
}

function updatePagination(key, action) {
  const current = Number(state.pagination[key] || 1);
  if (action === "prev") {
    state.pagination[key] = Math.max(1, current - 1);
  } else if (action === "next") {
    state.pagination[key] = current + 1;
  }
  renderAll();
}

function resetPaginationForGroup(group) {
  Object.entries(PAGINATION_GROUP_MAP).forEach(([key, value]) => {
    if (value === group) {
      state.pagination[key] = 1;
    }
  });
}

function updatePaginationPageSize(group, nextValue) {
  if (!PAGINATION_PAGE_SIZE_OPTIONS.includes(nextValue)) {
    return;
  }
  state.paginationOverrides[group] = nextValue;
  resetPaginationForGroup(group);
  renderAll();
}

function nowIso() {
  return new Date().toISOString();
}

function createId(prefix) {
  return `${prefix}_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
}

function createRequestId(prefix = "request") {
  const cleanPrefix = String(prefix || "request").trim() || "request";
  if (window.crypto?.randomUUID) {
    return `${cleanPrefix}_${window.crypto.randomUUID()}`;
  }
  return `${cleanPrefix}_${Date.now()}_${Math.random().toString(36).slice(2, 10)}`;
}

function isDeletedEntity(entity) {
  return Boolean(entity?.deletedAt || entity?.deleted_at);
}

function getActiveCustomers() {
  return state.customers.filter((customer) => !isDeletedEntity(customer));
}

function getVisibleCustomers() {
  const keyword = normalizeText(state.customerSearchTerm);
  return getActiveCustomers().filter((customer) => (
    normalizeText(`${customer.name} ${customer.phone} ${customer.address} ${customer.zaloUrl}`).includes(keyword)
  ));
}

function getDeletedCustomers() {
  return state.customers.filter((customer) => isDeletedEntity(customer));
}

function getActiveSuppliers() {
  return state.suppliers.filter((supplier) => !isDeletedEntity(supplier));
}

function getVisibleSuppliers() {
  const keyword = normalizeText(state.supplierSearchTerm);
  return getActiveSuppliers().filter((supplier) => (
    normalizeText(`${supplier.name} ${supplier.phone} ${supplier.address} ${supplier.note}`).includes(keyword)
  ));
}

function getDeletedSuppliers() {
  return state.suppliers.filter((supplier) => isDeletedEntity(supplier));
}

function getVisibleOrders() {
  const customerFilterId = String(state.orderFilterCustomerId || "");
  const sourceFilter = String(state.orderSourceFilter || "all").trim().toLowerCase();
  return state.carts.filter((cart) => {
    if (getPendingDocumentCancelRequest("order", cart.id)) return true;
    if (["draft", "committed"].includes(cart.status)) return true;
    if (cart.paymentStatus === "paid") return state.showPaidOrders;
    if (cart.status === "cancelled") return state.showArchivedCarts && state.showCancelledOrders;
    return state.showArchivedCarts;
  }).filter((cart) => {
    if (customerFilterId && String(cart.customerId || "") !== customerFilterId) return false;
    const createdMode = String(cart.createdMode || cart.created_mode || "normal").trim().toLowerCase();
    if (sourceFilter === "online" && createdMode !== "online") return false;
    if (sourceFilter === "system" && createdMode === "online") return false;
    if (!state.orderSearchTerm) return true;
    const haystack = normalizeText(`${cart.customerName} ${cart.orderCode} ${cart.items.map((item) => item.productName).join(" ")}`);
    return haystack.includes(normalizeText(state.orderSearchTerm));
  });
}

function getVisiblePurchases() {
  return state.purchases
    .filter((purchase) => {
      if (getPendingDocumentCancelRequest("purchase", purchase.id)) {
        return true;
      }
      if (!state.showCancelledPurchases && purchase.status === "cancelled") {
        return false;
      }
      return state.showPaidPurchases || purchase.status !== "paid";
    })
    .filter((purchase) => {
      if (!state.purchaseSearchTerm) {
        return true;
      }
      const haystack = normalizeText(`${purchase.supplierName} ${purchase.receiptCode} ${purchase.note || ""} ${purchase.sourceName || purchase.source_name || ""} ${purchase.sourceCode || purchase.source_code || ""} ${purchase.items.map((item) => item.productName).join(" ")}`);
      return haystack.includes(normalizeText(state.purchaseSearchTerm));
    });
}

function readStorage(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

function writeStorage(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Ignore storage errors in this MVP.
  }
}

function trackOnlineOrderUpdates(carts = []) {
  const currentVersions = {};
  (Array.isArray(carts) ? carts : []).forEach((cart) => {
    const createdMode = String(cart?.createdMode || cart?.created_mode || "").trim().toLowerCase();
    if (createdMode !== "online" || String(cart?.status || "draft").trim().toLowerCase() !== "draft") return;
    const cartId = String(cart?.id || "").trim();
    const updatedAt = String(cart?.updatedAt || cart?.updated_at || cart?.createdAt || cart?.created_at || "").trim();
    if (cartId && updatedAt) currentVersions[cartId] = updatedAt;
  });

  const previousVersions = readStorage(STORAGE_KEYS.onlineOrderSnapshots, null);
  const existingNotifications = readStorage(STORAGE_KEYS.onlineOrderNotifications, []);
  const notifications = Array.isArray(existingNotifications) ? existingNotifications : [];
  const changes = previousVersions && typeof previousVersions === "object"
    ? Object.entries(currentVersions).filter(([cartId, updatedAt]) => previousVersions[cartId] !== updatedAt)
    : [];

  if (changes.length) {
    const notificationsByCartId = new Map(notifications.map((item) => [String(item.cartId), item]));
    changes.forEach(([cartId, updatedAt]) => {
      const cart = carts.find((entry) => String(entry?.id) === cartId);
      notificationsByCartId.set(cartId, {
        cartId,
        customerName: String(cart?.customerName || "Khách hàng"),
        updatedAt,
      });
    });
    state.onlineOrderNotifications = Array.from(notificationsByCartId.values());
    writeStorage(STORAGE_KEYS.onlineOrderNotifications, state.onlineOrderNotifications);
    // #Issue181: Báo ngay khi server state có đơn online mới hoặc khách vừa bổ sung vào đơn nháp.
    showToast(`Có ${changes.length} đơn hàng online mới hoặc vừa được khách bổ sung. Bấm chuông để xem.`);
  } else {
    state.onlineOrderNotifications = notifications;
  }
  writeStorage(STORAGE_KEYS.onlineOrderSnapshots, currentVersions);
}

function getProductById(productId) {
  return state.products.find((product) => Number(product.id) === Number(productId)) || null;
}

function getTodayDateInputValue() {
  return new Date().toISOString().slice(0, 10);
}

function resetQuickSaleDraft() {
  state.quickSaleDraft = {
    targetCartId: null,
    customerText: "",
    documentDate: getTodayDateInputValue(),
    note: "",
    discountAmount: "",
    productText: "",
    quantity: "1",
    unitPrice: "",
    isGift: false,
    finalStatus: "completed",
    markPaid: false,
    items: [],
    submitting: false,
    panelCollapsed: state.quickSaleDraft?.panelCollapsed ?? true,
  };
}

function resetQuickPurchaseDraft() {
  state.quickPurchaseDraft = {
    targetPurchaseId: null,
    supplierText: "",
    documentDate: getTodayDateInputValue(),
    note: "",
    discountAmount: "",
    productText: "",
    quantity: "1",
    unitCost: "",
    finalStatus: "received",
    markPaid: false,
    items: [],
    submitting: false,
    panelCollapsed: state.quickPurchaseDraft?.panelCollapsed ?? true,
  };
}

function cloneActiveCartIntoQuickSaleDraft(options = {}) {
  const cart = getActiveCart();
  if (!cart) {
    throw new Error("Chưa có đơn hàng đang mở để lấy nhanh.");
  }
  state.quickSaleDraft.targetCartId = options.editTarget ? String(cart.id || "") : null;
  state.quickSaleDraft.customerText = String(cart.customerName || "").trim();
  state.quickSaleDraft.note = String(cart.note || "").trim();
  state.quickSaleDraft.discountAmount = String(cart.discountAmount || "");
  state.quickSaleDraft.documentDate = getTodayDateInputValue();
  state.quickSaleDraft.items = (Array.isArray(cart.items) ? cart.items : []).map((item) => ({
    productId: Number(item.productId || item.product_id || 0),
    productName: String(item.productName || "").trim(),
    quantity: Number(item.quantity || 0),
    unitPrice: Number(item.unitPrice || item.unit_price || 0),
  })).filter((item) => item.productId > 0 && item.quantity > 0);
  state.quickSaleDraft.lastResult = null;
  state.quickSaleDraft.submitting = false;
}

// #Issue 171: Sửa lỗi nhập hàng xử lý nhanh ko nhập được đơn đang mở
function cloneActivePurchaseIntoQuickPurchaseDraft(options = {}) {
  const purchase = getActivePurchase();
  if (!purchase) {
    throw new Error("Chưa có phiếu nhập đang mở để lấy nhanh.");
  }
  state.quickPurchaseDraft.targetPurchaseId = options.editTarget ? String(purchase.id || "") : null;
  state.quickPurchaseDraft.supplierText = String(purchase.supplierName || "").trim();
  state.quickPurchaseDraft.note = String(purchase.note || "").trim();
  state.quickPurchaseDraft.discountAmount = String(purchase.discountAmount || "");
  state.quickPurchaseDraft.documentDate = getTodayDateInputValue();
  state.quickPurchaseDraft.items = (Array.isArray(purchase.items) ? purchase.items : []).map((item) => ({
    productId: Number(item.productId || item.product_id || 0),
    productName: String(item.productName || "").trim(),
    quantity: Number(item.quantity || 0),
    unitCost: Number(item.unitCost || item.unit_cost || 0),
    discountAmount: Number(item.discountAmount || item.discount_amount || 0),
    inputQuantity: item.inputQuantity ?? item.input_quantity ?? item.quantity,
    inputUnit: item.inputUnit ?? item.input_unit ?? "",
    conversionFactor: Number(item.conversionFactor ?? item.conversion_factor ?? 1),
    batchCode: String(item.batchCode || item.batch_code || "").trim(),
    expiryInputMode: item.expiryInputMode || item.expiry_input_mode || "direct",
    manufactureDate: item.manufactureDate || item.manufacture_date || "",
    expiryDate: item.expiryDate || item.expiry_date || "",
  })).filter((item) => item.productId > 0 && item.quantity > 0);
  state.quickPurchaseDraft.lastResult = null;
  state.quickPurchaseDraft.submitting = false;
}

function getCartById(cartId) {
  return getSalesDomainHelpers().getCartById(cartId);
}

function getActiveCart() {
  return getSalesDomainHelpers().getActiveCart();
}

function getDraftCarts() {
  return state.carts.filter((cart) => cart.status === "draft");
}

function getActivePurchase() {
  return getPurchasesDomainHelpers().getActivePurchase();
}

function decoratePurchase(purchase) {
  return getPurchasesDomainHelpers().decoratePurchase(purchase);
}

function canMarkPurchasePaid(purchase) {
  return getPurchasesDomainHelpers().canMarkPurchasePaid(purchase);
}

function hasPurchaseSupplier(purchase) {
  return getPurchasesDomainHelpers().hasPurchaseSupplier(purchase);
}

function canReceivePurchase(purchase) {
  return getPurchasesDomainHelpers().canReceivePurchase(purchase);
}

function canEditPurchaseExpiryMetadata(purchase) {
  return getPurchasesDomainHelpers().canEditPurchaseExpiryMetadata(purchase);
}

function resolvePurchaseItemExpiryMeta(purchase, item) {
  return getPurchasesDomainHelpers().resolvePurchaseItemExpiryMeta(purchase, item);
}

function isRepairableInvalidPurchase(purchase) {
  return getPurchasesDomainHelpers().isRepairableInvalidPurchase(purchase);
}

function isDraftCart(cart) {
  return Boolean(cart && cart.status === "draft");
}

function canDeleteCart(cart) {
  return isDraftCart(cart);
}

function canEditCartDiscount(cart) {
  return getSalesDomainHelpers().canEditCartDiscount(cart);
}

function canEditCartNote(cart) {
  return getSalesDomainHelpers().canEditCartNote(cart);
}

function getCartCostWarning(cart) {
  return getSalesDomainHelpers().getCartCostWarning(cart);
}

function canMergeCart(cart) {
  return getSalesDomainHelpers().canMergeCart(cart);
}

function startCartMergePreview(cartIds, options = {}) {
  return getSalesDomainHelpers().startCartMergePreview(cartIds, options);
}

function getPendingCartMergePreview() {
  return getSalesDomainHelpers().getPendingCartMergePreview();
}

function clearCartMergePreview() {
  return getSalesDomainHelpers().clearCartMergePreview();
}

function applyPendingCartMerge() {
  return getSalesDomainHelpers().applyPendingCartMerge();
}

function canEditPurchase(purchase) {
  return getPurchasesDomainHelpers().canEditPurchase(purchase);
}

function canEditPurchaseNote(purchase) {
  return getPurchasesDomainHelpers().canEditPurchaseNote(purchase);
}

function canMergePurchase(purchase) {
  return getPurchasesDomainHelpers().canMergePurchase(purchase);
}

function startPurchaseMergePreview(purchaseIds, options = {}) {
  return getPurchasesDomainHelpers().startPurchaseMergePreview(purchaseIds, options);
}

function getPendingPurchaseMergePreview() {
  return getPurchasesDomainHelpers().getPendingPurchaseMergePreview();
}

function clearPurchaseMergePreview() {
  return getPurchasesDomainHelpers().clearPurchaseMergePreview();
}

function applyPendingPurchaseMerge() {
  return getPurchasesDomainHelpers().applyPendingPurchaseMerge();
}

function canEditPurchaseDiscount(purchase) {
  return getPurchasesDomainHelpers().canEditPurchaseDiscount(purchase);
}

function isDraftPurchase(purchase) {
  return getPurchasesDomainHelpers().isDraftPurchase(purchase);
}

function canEditPurchaseSupplier(purchase) {
  return getPurchasesDomainHelpers().canEditPurchaseSupplier(purchase);
}

function canDeletePurchase(purchase) {
  return getPurchasesDomainHelpers().canDeletePurchase(purchase);
}

function canCancelPurchase(purchase) {
  return getPurchasesDomainHelpers().canCancelPurchase(purchase);
}

function isLockedPurchase(purchase) {
  return getPurchasesDomainHelpers().isLockedPurchase(purchase);
}

function isPurchaseStructureLockedByProcurementBatch(purchase) {
  return getPurchasesDomainHelpers().isPurchaseStructureLockedByProcurementBatch(purchase);
}

function canManageProcurementBatchStructure() {
  return getPurchasesDomainHelpers().canManageProcurementBatchStructure();
}

function isProcurementBatchModeActive() {
  return getPurchasesDomainHelpers().isProcurementBatchModeActive();
}

function getInventoryAdjustmentReason(productId) {
  return getInventoryDomainHelpers().getInventoryAdjustmentReason(productId);
}

function setInventoryAdjustmentReason(productId, value) {
  return getInventoryDomainHelpers().setInventoryAdjustmentReason(productId, value);
}

function decorateCart(cart) {
  return getSalesDomainHelpers().decorateCart(cart);
}

function syncSalesState() {
  state.customers = (Array.isArray(state.customers) ? state.customers : [])
    .map((customer) => {
      const avatarUrl = String(customer.avatar_url || customer.avatarUrl || "").trim();
      const zaloId = String(customer.zalo_id || customer.zaloId || "").trim();
      const zaloUrl = String(customer.zaloUrl || customer.zalo_url || "").trim();
      const groupId = customer.zalo_group_id || customer.zaloGroupId || null;
      const matchedGroup = groupId && Array.isArray(state.zaloGroups) ? state.zaloGroups.find(g => String(g.id) === String(groupId)) : null;
      const groupName = matchedGroup ? matchedGroup.name : (customer.group_name || customer.groupName || null);
      const groupZaloUrl = matchedGroup ? matchedGroup.zalo_url : (customer.group_zalo_url || customer.groupZaloUrl || null);
      return {
        id: customer.id || createId("customer"),
        name: String(customer.name || "").trim(),
        phone: String(customer.phone || "").trim(),
        address: String(customer.address || "").trim(),
        zaloUrl: zaloUrl,
        zalo_url: zaloUrl,
        avatar_url: avatarUrl,
        avatarUrl: avatarUrl,
        zalo_id: zaloId,
        zaloId: zaloId,
        zalo_group_id: groupId,
        group_name: groupName,
        group_zalo_url: groupZaloUrl,
        deletedAt: customer.deletedAt || customer.deleted_at || null,
        createdAt: customer.createdAt || nowIso(),
        updatedAt: customer.updatedAt || customer.createdAt || nowIso(),
      };
    })
    .filter((customer) => customer.name)
    .sort((left, right) => left.name.localeCompare(right.name, "vi"));

  state.suppliers = (Array.isArray(state.suppliers) ? state.suppliers : [])
    .map((supplier) => ({
      id: supplier.id || createId("supplier"),
      name: String(supplier.name || "").trim(),
      phone: String(supplier.phone || "").trim(),
      address: String(supplier.address || "").trim(),
      note: String(supplier.note || "").trim(),
      deletedAt: supplier.deletedAt || supplier.deleted_at || null,
      createdAt: supplier.createdAt || nowIso(),
      updatedAt: supplier.updatedAt || supplier.createdAt || nowIso(),
    }))
    .filter((supplier) => supplier.name)
    .sort((left, right) => left.name.localeCompare(right.name, "vi"));

  state.carts = (Array.isArray(state.carts) ? state.carts : [])
    .map(decorateCart)
    .sort((left, right) => new Date(right.updatedAt) - new Date(left.updatedAt));

  state.purchases = (Array.isArray(state.purchases) ? state.purchases : [])
    .map((purchase) => {
      const normalizedSource = normalizePurchaseSourcePayload(purchase);
      return decoratePurchase({
        ...purchase,
        note: normalizedSource.note,
        sourceType: normalizedSource.sourceType,
        source_type: normalizedSource.sourceType,
        sourceCode: normalizedSource.sourceCode,
        source_code: normalizedSource.sourceCode,
        sourceName: normalizedSource.sourceName,
        source_name: normalizedSource.sourceName,
        isRepairableInvalid: Boolean(purchase.isRepairableInvalid ?? purchase.repairableInvalid),
        repairableInvalid: Boolean(purchase.repairableInvalid ?? purchase.isRepairableInvalid),
      });
    })
    .sort((left, right) => new Date(right.updatedAt) - new Date(left.updatedAt));

  const activeEditableCartExists = state.carts.some(
    (cart) => cart.id === state.activeCartId && (["draft", "committed"].includes(cart.status) || cart._adminEditMode)
  );
  if (state.activeCartId && !activeEditableCartExists) {
    state.activeCartId = null;
  }

  if (
    state.pendingCartMergeCustomerId &&
    !state.carts.some((cart) => cart.status === "committed" && cart.customerId === state.pendingCartMergeCustomerId)
  ) {
    state.pendingCartMergeCustomerId = "";
    state.pendingCartMergeCustomerName = "";
  }

  const activePurchaseExists = state.purchases.some(
    (purchase) => purchase.id === state.activePurchaseId
  );
  if (!activePurchaseExists) {
    state.activePurchaseId = state.purchases[0]?.id || null;
  }

  writeStorage(STORAGE_KEYS.activeCartId, state.activeCartId);
  writeStorage(STORAGE_KEYS.activePurchaseId, state.activePurchaseId);
  writeStorage(STORAGE_KEYS.activeMenu, state.activeMenu);
  writeStorage(STORAGE_KEYS.menuCollapsed, state.menuCollapsed);
}

function readLegacyCollections() {
  return getSyncRuntimeHelpers().readLegacyCollections();
}

function hasAnySyncedData(payload) {
  return getSyncRuntimeHelpers().hasAnySyncedData(payload);
}

function getSyncPayload(keys = SYNC_COLLECTION_KEYS) {
  return getSyncRuntimeHelpers().getSyncPayload(keys);
}

function getRuntimeVersionPayload(payload = {}) {
  const runtimePayload = payload.runtime_version || payload;
  if (payload.app && !runtimePayload.app) {
    return {
      ...runtimePayload,
      app: payload.app,
    };
  }
  return runtimePayload;
}

function normalizeRuntimeVersion(payload = {}) {
  const runtimePayload = getRuntimeVersionPayload(payload);
  const stateVersion = runtimePayload.state || runtimePayload.updated_at || {};
  return {
    products: String(runtimePayload.products || ""),
    transactions: String(runtimePayload.transactions || ""),
    customers: String(stateVersion.customers || ""),
    suppliers: String(stateVersion.suppliers || ""),
    carts: String(stateVersion.carts || ""),
    purchases: String(stateVersion.purchases || ""),
    appVersion: String(runtimePayload.app?.version || ""),
  };
}

function normalizeAppInfo(payload = {}) {
  const app = payload.app || payload;
  return {
    name: String(app.name || ""),
    version: String(app.version || ""),
  };
}

function normalizePaginationConfig(payload = {}) {
  const pagination = payload.pagination || payload;
  return {
    itemsPerPage: normalizePositiveInteger(pagination.items_per_page ?? pagination.itemsPerPage, 10),
    documentsPerPage: normalizePositiveInteger(pagination.documents_per_page ?? pagination.documentsPerPage, 10),
  };
}

function normalizeDebugConfig(payload = {}) {
  const debug = payload.debug || payload;
  return {
    syncState: Boolean(debug.sync_state ?? debug.syncState),
  };
}

function updatePaginationConfig(payload = {}) {
  state.paginationConfig = normalizePaginationConfig(payload);
}

function updateDebugConfig(payload = {}) {
  state.debug = normalizeDebugConfig(payload);
}

function normalizeProcurementPayload(payload = {}) {
  const config = payload.config || {};
  const permissions = payload.permissions || {};
  return {
    mode: String(payload.mode || "daily"),
    lock: payload.lock || null,
    lockTimeoutMinutes: normalizePositiveInteger(payload.lock_timeout_minutes ?? payload.lockTimeoutMinutes, 180),
    config: {
      batchPlannerEnabled: Boolean(config.batch_planner_enabled ?? config.batchPlannerEnabled ?? true),
      allowDailyQuickShortageFlow: Boolean(config.allow_daily_quick_shortage_flow ?? config.allowDailyQuickShortageFlow ?? true),
      requiredLoginForBatchMode: Boolean(config.required_login_for_batch_mode ?? config.requiredLoginForBatchMode ?? true),
    },
    permissions: {
      canManageBatch: Boolean(permissions.can_manage_batch ?? permissions.canManageBatch),
      isLockOwner: Boolean(permissions.is_lock_owner ?? permissions.isLockOwner),
    },
  };
}

function updateProcurementStatus(payload = {}) {
  state.procurement = normalizeProcurementPayload(payload);
}

const LEGACY_AUTO_PURCHASE_NOTE_RE = /^Thiếu hàng cho đơn(?: của)?\s+(.+)$/i;

function extractLegacyPurchaseSourceName(note) {
  const cleanNote = String(note || "").trim();
  const match = cleanNote.match(LEGACY_AUTO_PURCHASE_NOTE_RE);
  return match ? String(match[1] || "").trim() : "";
}

function normalizePurchaseSourcePayload(purchase = {}) {
  const cleanNote = String(purchase.note || "").trim();
  const legacySourceName = extractLegacyPurchaseSourceName(cleanNote);
  const cleanSourceType = String(purchase.sourceType || purchase.source_type || "").trim() || (legacySourceName ? "cart" : "");
  const cleanSourceCode = String(purchase.sourceCode || purchase.source_code || "").trim();
  const cleanSourceName = String(purchase.sourceName || purchase.source_name || "").trim() || legacySourceName;
  return {
    sourceType: cleanSourceType,
    source_type: cleanSourceType,
    sourceCode: cleanSourceCode,
    source_code: cleanSourceCode,
    sourceName: cleanSourceName,
    source_name: cleanSourceName,
    note: legacySourceName ? "" : cleanNote,
  };
}

function updateAppInfo(payload = {}) {
  const nextAppInfo = normalizeAppInfo(payload);
  if (nextAppInfo.name) {
    currentAppInfo.name = nextAppInfo.name;
  }
  if (nextAppInfo.version) {
    currentAppInfo.version = nextAppInfo.version;
  }
}

function updateRuntimeVersion(payload = {}) {
  updateDebugConfig(payload);
  return getSyncRuntimeHelpers().updateRuntimeVersion(payload);
}

function hasRuntimeVersionChanged(payload = {}) {
  return getSyncRuntimeHelpers().hasRuntimeVersionChanged(payload);
}

function hasInteractiveInputFocus() {
  const activeElement = document.activeElement;
  return Boolean(
    activeElement &&
    activeElement.matches(
      'input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="reset"]), textarea, select, [contenteditable="true"]'
    )
  );
}

function shouldAutoRefresh() {
  if (document.hidden || isRefreshingState || autoRefreshInFlight || persistScheduled || pendingPersistCollections.size) {
    return false;
  }
  if (hasInteractiveInputFocus()) {
    return false;
  }
  return true;
}

async function checkForRemoteUpdates() {
  return getSyncRuntimeHelpers().checkForRemoteUpdates();
}

function startAutoRefreshLoop() {
  return getSyncRuntimeHelpers().startAutoRefreshLoop();
}

async function migrateLegacyCollectionsIfNeeded(serverPayload) {
  return getSyncRuntimeHelpers().migrateLegacyCollectionsIfNeeded(serverPayload);
}

async function persistCollections(keys = SYNC_COLLECTION_KEYS, options = {}) {
  return getSyncRuntimeHelpers().persistCollections(keys, options);
}

async function persistCollectionsWithoutConflictCheck(keys = SYNC_COLLECTION_KEYS, options = {}) {
  return getSyncRuntimeHelpers().persistCollectionsWithoutConflictCheck(keys, options);
}

function queuePersistCollections(keys = []) {
  return getSyncRuntimeHelpers().queuePersistCollections(keys);
}

async function flushPendingPersistCollections() {
  return getSyncRuntimeHelpers().flushPendingPersistCollections();
}

function loadSalesState() {
  return getSyncRuntimeHelpers().loadSalesState();
}

function saveAndRenderAll(changedCollections = []) {
  return getSyncRuntimeHelpers().saveAndRenderAll(changedCollections, renderAll);
}

// #Issue173: Loại bỏ procurement-planner khỏi danh sách vì màn này đã có refreshProcurementPlanner riêng
const BUSINESS_FRESHNESS_MENUS = new Set(["inventory", "product-movements", "create-order", "orders", "purchases"]);
const PROCUREMENT_FLOW_RELATED_MENUS = new Set(["procurement-planner", "purchases", "suppliers"]);

function scheduleBusinessScreenRefresh(menu) {
  if (!BUSINESS_FRESHNESS_MENUS.has(menu)) {
    return;
  }
  if (isRefreshingState || persistScheduled || pendingPersistCollections.size) {
    return;
  }
  window.setTimeout(async () => {
    if (
      state.activeMenu !== menu ||
      document.hidden ||
      isRefreshingState ||
      persistScheduled ||
      pendingPersistCollections.size
    ) {
      return;
    }
    // #Issue173: Sử dụng checkForRemoteUpdates() có throttle và tự động dời chu kỳ timer 8s tiếp theo
    try {
      await checkForRemoteUpdates();
    } catch (error) {
      showToast(`Không tải lại được dữ liệu mới: ${error.message}`, true);
    }
  }, 0);
}

function resetProcurementPlannerBatchSessionState() {
  state.procurementPlanner.startConflicts = [];
  state.procurementPlanner.extraRows = [];
  state.procurementPlanner.extraExpanded = false;
  state.procurementPlanner.extraSearchTerm = "";
  state.procurementPlanner.reviewOpen = false;
  state.procurementPlanner.reviewPurchaseIds = [];
  state.procurementPlanner.reviewIndex = 0;
}

async function finishActiveProcurementBatch({
  refreshPlanner = false,
  showToastMessage = false,
  toastMessage = "",
} = {}) {
  const payload = await apiRequest("/api/procurement/batch/finish", {
    method: "POST",
    body: JSON.stringify({}),
  });
  resetProcurementPlannerBatchSessionState();
  updateProcurementStatus(payload);
  if (refreshPlanner) {
    await refreshProcurementPlanner();
  }
  if (showToastMessage) {
    showToast(toastMessage || payload.message || "Đã kết thúc kỳ gom nhập.");
  }
  return payload;
}

function isProcurementFlowRelatedMenu(menu) {
  return PROCUREMENT_FLOW_RELATED_MENUS.has(String(menu || "").trim());
}

function canCurrentUserFinishActiveProcurementBatch() {
  return Boolean(
    state.admin?.authenticated
    && state.procurement?.mode === "batch"
    && state.procurement?.permissions?.isLockOwner
  );
}

function getProcurementLockAlertNode(menu) {
  const cleanMenu = String(menu || "").trim();
  if (!cleanMenu || !PROCUREMENT_LOCK_ALERT_TARGETS[cleanMenu]) {
    return null;
  }
  const cachedNode = procurementLockAlertNodes.get(cleanMenu);
  if (cachedNode && cachedNode.isConnected) {
    return cachedNode;
  }
  const panel = document.querySelector(PROCUREMENT_LOCK_ALERT_TARGETS[cleanMenu]);
  if (!panel) {
    return null;
  }
  let node = panel.querySelector(`[data-procurement-lock-alert="${cleanMenu}"]`);
  if (!node) {
    node = document.createElement("article");
    node.className = "inline-alert warning";
    node.dataset.procurementLockAlert = cleanMenu;
    node.hidden = true;
    const panelHeading = panel.querySelector(".panel-heading");
    if (panelHeading?.nextSibling) {
      panel.insertBefore(node, panelHeading.nextSibling);
    } else {
      panel.append(node);
    }
  }
  procurementLockAlertNodes.set(cleanMenu, node);
  return node;
}

function renderProcurementLockAlerts() {
  const isBatchMode = state.procurement?.mode === "batch";
  const lock = state.procurement?.lock || null;
  const lockOwner = String(lock?.owner_username || "").trim();
  const expiryText = formatDate(lock?.expires_at || lock?.expiresAt || "");
  const canManageBatch = Boolean(state.procurement?.permissions?.canManageBatch);
  const isLockOwner = Boolean(state.procurement?.permissions?.isLockOwner);
  Object.keys(PROCUREMENT_LOCK_ALERT_TARGETS).forEach((menu) => {
    const node = getProcurementLockAlertNode(menu);
    if (!node) {
      return;
    }
    if (!isBatchMode) {
      node.hidden = true;
      node.innerHTML = "";
      return;
    }
    const roleMessage = isLockOwner
      ? "Bạn đang là người giữ khóa batch này."
      : (canManageBatch
        ? "Batch mode đang được giữ bởi user khác, nên các màn liên quan có thể bị siết quyền thao tác."
        : "Bạn đang ở chế độ theo dõi khi batch mode còn active lock.");
    const ownerText = lockOwner ? `Lock đang do ${escapeHtml(lockOwner)} giữ` : "Lock batch đang active";
    const expirySuffix = expiryText ? ` tới ${escapeHtml(expiryText)}` : "";
    const menuMessage = PROCUREMENT_LOCK_ALERT_MESSAGES[menu] || "";
    node.hidden = false;
    node.innerHTML = `
      <strong>Kỳ gom nhập đang active lock</strong><br>
      <span>${ownerText}${expirySuffix}.</span><br>
      <span>${escapeHtml(roleMessage)} ${escapeHtml(menuMessage)}</span>
    `;
  });
}

function executeMenuSwitch(menu, { recordHistory = true } = {}) {
  if (state.admin?.enableLogin && !state.admin?.authenticated && menu !== "login") {
    showToast("Cần login trước khi dùng hệ thống.", true);
    menu = "login";
  }
  const result = getNavigationRuntimeHelpers().switchMenu(menu, { recordHistory });
  if (menu === "reports") {
    window.setTimeout(async () => {
      try {
        await refreshReportData();
        renderReports();
      } catch (error) {
        showToast(error.message, true);
      }
    }, 0);
  }
  if (menu === "products" || menu === "history") {
    window.setTimeout(async () => {
      try {
        await refreshProductAuxData({ sessionActivity: "passive" });
        if (menu === "products") {
          renderProductHistory();
        }
        if (menu === "history") {
          renderDeletedProducts();
        }
      } catch (error) {
        showToast(error.message, true);
      }
    }, 0);
  }
  if (menu === "admin" && state.admin?.isAdmin) {
    window.setTimeout(() => {
      void refreshAdminLegacyAudit({ sessionActivity: "passive", showErrorToast: true });
    }, 0);
  }
  if (menu === "procurement-planner") {
    window.setTimeout(() => {
      void refreshProcurementPlanner().catch((error) => showToast(error.message, true));
    }, 0);
  }
  scheduleBusinessScreenRefresh(menu);
  renderProcurementLockAlerts();
  return result;
}

function requestProcurementFlowExitIfNeeded({
  targetMenu,
  recordHistory = true,
  targetHistoryIndex = null,
} = {}) {
  const cleanTargetMenu = String(targetMenu || "").trim();
  if (
    !cleanTargetMenu
    || cleanTargetMenu === state.activeMenu
    || !canCurrentUserFinishActiveProcurementBatch()
    || !isProcurementFlowRelatedMenu(state.activeMenu)
    || isProcurementFlowRelatedMenu(cleanTargetMenu)
  ) {
    return false;
  }
  if (procurementBatchExitInFlight) {
    showToast("Đang kết thúc kỳ gom nhập. Vui lòng chờ một chút.", true);
    return true;
  }
  const shouldFinishBatch = window.confirm(
    "Kỳ gom nhập vẫn đang bật.\n\nChọn OK để kết thúc kỳ gom và rời flow Xử lý nhập thiếu.\nChọn Cancel để giữ nguyên batch mode và chọn tiếp có ở lại hay chuyển màn."
  );
  if (!shouldFinishBatch) {
    const shouldStayInCurrentScreen = window.confirm(
      "Batch mode vẫn đang active lock.\n\nChọn OK để ở lại màn hiện tại.\nChọn Cancel để chuyển sang màn khác nhưng vẫn giữ nguyên batch mode."
    );
    if (shouldStayInCurrentScreen) {
      return true;
    }
    if (Number.isInteger(targetHistoryIndex) && targetHistoryIndex >= 0) {
      state.menuHistoryIndex = targetHistoryIndex;
      executeMenuSwitch(cleanTargetMenu, { recordHistory: false });
    } else {
      executeMenuSwitch(cleanTargetMenu, { recordHistory });
    }
    showToast("Đã chuyển màn khác và giữ nguyên batch mode đang active.");
    return true;
  }
  procurementBatchExitInFlight = true;
  window.setTimeout(async () => {
    try {
      await finishActiveProcurementBatch({
        showToastMessage: true,
        toastMessage: "Đã kết thúc kỳ gom nhập trước khi rời flow xử lý nhập thiếu.",
      });
      if (Number.isInteger(targetHistoryIndex) && targetHistoryIndex >= 0) {
        state.menuHistoryIndex = targetHistoryIndex;
        executeMenuSwitch(cleanTargetMenu, { recordHistory: false });
      } else {
        executeMenuSwitch(cleanTargetMenu, { recordHistory });
      }
    } catch (error) {
      showToast(error.message, true);
    } finally {
      procurementBatchExitInFlight = false;
    }
  }, 0);
  return true;
}

function switchMenu(menu, { recordHistory = true } = {}) {
  const cleanMenu = String(menu || "").trim();
  if (requestProcurementFlowExitIfNeeded({ targetMenu: cleanMenu, recordHistory })) {
    return { blocked: true };
  }
  return executeMenuSwitch(cleanMenu, { recordHistory });
}
window.__switchMenu = switchMenu;

function navigateMenuHistory(direction) {
  if (direction === "back" && state.menuHistoryIndex > 0) {
    const targetHistoryIndex = state.menuHistoryIndex - 1;
    const targetMenu = state.menuHistory[targetHistoryIndex];
    if (requestProcurementFlowExitIfNeeded({ targetMenu, targetHistoryIndex })) {
      return { blocked: true };
    }
  }
  if (direction === "forward" && state.menuHistoryIndex < state.menuHistory.length - 1) {
    const targetHistoryIndex = state.menuHistoryIndex + 1;
    const targetMenu = state.menuHistory[targetHistoryIndex];
    if (requestProcurementFlowExitIfNeeded({ targetMenu, targetHistoryIndex })) {
      return { blocked: true };
    }
  }
  return getNavigationRuntimeHelpers().navigateMenuHistory(direction);
}

function setMenuCollapsed(collapsed, options) {
  return getNavigationRuntimeHelpers().setMenuCollapsed(collapsed, options);
}

function getCoreUi() {
  if (!coreUi) {
    coreUi = createCoreUi({
      state,
      dom: {
        menuPanel,
        menuToggleButton,
        viewSections,
        activeScreenBarTitle,
        onlineOrderNoticeButton,
        onlineOrderNoticeCount,
        appVersionButton,
        appVersionLabel,
        aboutContent,
        helpModal,
        helpModalBody,
        auditHistoryModal,
        auditHistoryModalBody,
        scrollTopButton,
        scrollBottomButton,
        navBackButton,
        navForwardButton,
        openHelpButton,
        screenToolbox,
        floatingSearchDock,
        floatingSearchToggle,
        floatingSearchInput,
        mobileQuery,
      },
      screenMeta: SCREEN_META,
      currentAppInfo,
      getLatestRuntimeVersion: () => latestRuntimeVersion,
      escapeHtml,
      formatDate,
      getCurrentScreenHelp,
      getFloatingSearchConfig,
      getFloatingSearchSourceInput,
      getFloatingSearchSourceShell,
      isMobileFloatingClusterMode,
      syncFloatingSearchFromSource,
      refreshSearchClearButtons,
    });
  }
  return coreUi;
}

function renderMenu() {
  getCoreUi().renderMenu();
}

function renderViewSections() {
  getCoreUi().renderViewSections();
}

function renderScreenHeader() {
  getCoreUi().renderScreenHeader();
}

function formatAppVersionLabel(version = currentAppInfo.version) {
  return getCoreUi().formatAppVersionLabel(version);
}

function renderAppVersion() {
  getCoreUi().renderAppVersion();
}

function renderAboutSection() {
  getCoreUi().renderAboutSection();
}

function renderHelpModal() {
  getCoreUi().renderHelpModal();
}

function renderAuditHistoryModal() {
  getCoreUi().renderAuditHistoryModal();
}

function setHelpOpen(nextValue) {
  return getNavigationRuntimeHelpers().setHelpOpen(nextValue);
}

function isMobileFloatingClusterMode() {
  return getNavigationRuntimeHelpers().isMobileFloatingClusterMode();
}

function isFloatingClusterAutoHidden(clusterKey) {
  return getNavigationRuntimeHelpers().isFloatingClusterAutoHidden(clusterKey);
}

function setFloatingClusterAutoHidden(clusterKey, nextValue) {
  return getNavigationRuntimeHelpers().setFloatingClusterAutoHidden(clusterKey, nextValue);
}

function revealFloatingCluster(clusterKey) {
  return getNavigationRuntimeHelpers().revealFloatingCluster(clusterKey);
}

function resetFloatingClusterAutoHide() {
  return getNavigationRuntimeHelpers().resetFloatingClusterAutoHide();
}

function interceptEdgeHiddenClusterReveal(event, clusterKey, container) {
  return getNavigationRuntimeHelpers().interceptEdgeHiddenClusterReveal(event, clusterKey, container);
}

function revealEdgeHiddenClusterFromViewportClick(event) {
  return getNavigationRuntimeHelpers().revealEdgeHiddenClusterFromViewportClick(event);
}

function renderScreenToolbox() {
  getCoreUi().renderScreenToolbox();
}

function scrollPageTo(position) {
  return getNavigationRuntimeHelpers().scrollPageTo(position);
}

function syncFloatingSearchFromSource() {
  return getNavigationRuntimeHelpers().syncFloatingSearchFromSource();
}

function syncFloatingSearchToSource(value) {
  return getNavigationRuntimeHelpers().syncFloatingSearchToSource(value);
}

function setFloatingSearchExpanded(nextValue, { focus = false } = {}) {
  return getNavigationRuntimeHelpers().setFloatingSearchExpanded(nextValue, { focus });
}

function hasFloatingSearchValue() {
  return getNavigationRuntimeHelpers().hasFloatingSearchValue();
}

function renderFloatingSearchDock() {
  getCoreUi().renderFloatingSearchDock();
}

function ensureCustomer(name) {
  return getEntityProductMutationHelpers().ensureCustomer(name);
}

function upsertCustomer(payload, customerId = null) {
  return getEntityProductMutationHelpers().upsertCustomer(payload, customerId);
}

function upsertSupplier(payload, supplierId = null, options = {}) {
  return getEntityProductMutationHelpers().upsertSupplier(payload, supplierId, options);
}

function getCustomerDeleteImpact(customerId) {
  const relatedCarts = state.carts.filter((cart) => cart.customerId === customerId);
  const draftCount = relatedCarts.filter((cart) => cart.status === "draft").length;
  const historyCount = relatedCarts.filter((cart) => cart.status !== "draft").length;
  return { draftCount, historyCount };
}

function getSupplierDeleteImpact(supplierName) {
  const relatedPurchases = state.purchases.filter(
    (purchase) => normalizeText(purchase.supplierName) === normalizeText(supplierName)
  );
  const activeCount = relatedPurchases.filter((purchase) =>
    ["draft", "ordered", "received"].includes(purchase.status)
  ).length;
  const historyCount = relatedPurchases.filter((purchase) =>
    !["draft", "ordered", "received"].includes(purchase.status)
  ).length;
  return { activeCount, historyCount };
}

function getProductDeleteImpact(productId) {
  const draftCartCount = state.carts.filter(
    (cart) =>
      cart.status === "draft" &&
      cart.items.some((item) => Number(item.productId) === Number(productId))
  ).length;
  const openPurchaseCount = state.purchases.filter(
    (purchase) =>
      ["draft", "ordered"].includes(purchase.status) &&
      purchase.items.some((item) => Number(item.productId) === Number(productId))
  ).length;
  return { draftCartCount, openPurchaseCount };
}

function deleteSupplier(supplierId) {
  return getEntityProductMutationHelpers().deleteSupplier(supplierId);
}

function resolveProductFromText(text) {
  const keyword = normalizeText(text);
  if (!keyword) {
    throw new Error("Hãy gõ tên sản phẩm.");
  }

  const exact = state.products.find((product) => normalizeText(product.name) === keyword);
  if (exact) {
    return exact;
  }

  const matches = state.products.filter((product) => normalizeText(product.name).includes(keyword));
  if (matches.length === 1) {
    return matches[0];
  }
  if (matches.length === 0) {
    throw new Error("Không tìm thấy sản phẩm phù hợp.");
  }
  throw new Error("Có nhiều sản phẩm khớp. Hãy gõ cụ thể hơn.");
}

function resolveCustomerFromText(text) {
  const keyword = normalizeText(text);
  if (!keyword) {
    throw new Error("Hãy nhập tên khách hàng.");
  }

  const exact = getActiveCustomers().find((customer) => normalizeText(customer.name) === keyword);
  if (exact) {
    return exact;
  }

  const matches = getActiveCustomers().filter((customer) => normalizeText(customer.name).includes(keyword));
  if (matches.length === 1) {
    return matches[0];
  }
  if (matches.length > 1) {
    throw new Error("Có nhiều khách hàng khớp. Hãy gõ rõ hơn.");
  }

  return ensureCustomer(text);
}

function setActiveCart(cartId) {
  const cart = getCartById(cartId);
  if (!cart || !["draft", "committed"].includes(String(cart.status || "").trim())) {
    return;
  }

  state.activeCartId = cart.id;
  state.activeCartPanelCollapsed = mobileQuery.matches;
  customerLookupInput.value = cart.customerName;
  saveAndRenderAll();
}

function setActivePurchase(purchaseId) {
  return getPurchasesDomainHelpers().setActivePurchase(purchaseId);
}

function openCartForCustomer(customerName, options = {}) {
  return getSalesDomainHelpers().openCartForCustomer(customerName, options);
}

function openOrdersForCustomer(customerId) {
  const result = getSalesDomainHelpers().openOrdersForCustomer(customerId);
  if (orderSearchInput) {
    orderSearchInput.value = state.orderSearchTerm || "";
  }
  return result;
}

function startInventoryOutFlow(productId) {
  return getSalesDomainHelpers().startInventoryOutFlow(productId);
}

function startInventoryInFlow(productId) {
  return getPurchasesDomainHelpers().startInventoryInFlow(productId);
}

function updateCart(cartId, updater) {
  return getSalesDomainHelpers().updateCart(cartId, updater);
}

function getCommittedCarts() {
  return getSalesDomainHelpers().getCommittedCarts();
}

function getPendingCarts() {
  return getSalesDomainHelpers().getPendingCarts();
}

function createNewDraftForPendingMergeCustomer() {
  return getSalesDomainHelpers().createNewDraftForPendingMergeCustomer();
}

function clearPendingCartMergePrompt() {
  return getSalesDomainHelpers().clearPendingCartMergePrompt();
}

function getPendingMergeCommittedCarts() {
  return getSalesDomainHelpers().getPendingMergeCommittedCarts();
}

function toggleProductInActiveCart(productId, checked) {
  return getSalesDomainHelpers().toggleProductInActiveCart(productId, checked);
}

function updateCartItem(itemId, changes) {
  return getSalesDomainHelpers().updateCartItem(itemId, changes);
}

async function saveCartItem(itemId, changes) {
  const cart = getActiveCart();
  if (!cart) throw new Error("Không có đơn hàng đang mở.");
  if (cart._adminEditMode) return updateCartItem(itemId, changes);
  // #Issue133: A line save sends one row, not a replacement of the carts collection.
  // #Issue167: Hỗ trợ discount_amount theo từng sản phẩm
  const result = await apiRequest("/api/carts/item", {
    method: "POST",
    body: JSON.stringify({
      cart_id: cart.id,
      item_id: itemId,
      expected_updated_at: cart.updatedAt,
      quantity: changes.quantity,
      input_quantity: changes.inputQuantity,
      input_unit: changes.inputUnit,
      conversion_factor: changes.conversionFactor,
      unit_price: changes.unitPrice,
      discount_amount: changes.discountAmount ?? changes.discount_amount ?? 0,
    }),
  });
  state.carts = state.carts.map((entry) => entry.id === result.cart.id ? decorateCart(result.cart) : entry);
  // Refresh the collection version together with its data, so later sync cannot overwrite other clients.
  await refreshData();
}

function changeItemQuantity(itemId, delta) {
  const cart = getActiveCart();
  if (!cart) {
    throw new Error("Không có giỏ hàng đang mở.");
  }

  const item = cart.items.find((entry) => entry.id === itemId);
  if (!item) {
    throw new Error("Không tìm thấy dòng hàng.");
  }

  const nextQuantity = Number((item.quantity + delta).toFixed(2));
  if (nextQuantity <= 0) {
    removeCartItem(itemId);
    return;
  }

  updateCartItem(itemId, { quantity: nextQuantity });
}

function removeCartItem(itemId) {
  return getSalesDomainHelpers().removeCartItem(itemId);
}

function cancelCart(cartId) {
  const cart = getCartById(cartId);
  if (!cart) {
    return;
  }

  updateCart(cartId, (currentCart) => ({
    ...currentCart,
    status: "cancelled",
    cancelledAt: nowIso(),
    updatedAt: nowIso(),
  }));

  if (state.activeCartId === cartId) {
    state.activeCartId = getDraftCarts().find((entry) => entry.id !== cartId)?.id || null;
  }

  saveAndRenderAll(["carts"]);
}

function deleteCart(cartId) {
  const cart = getCartById(cartId);
  if (!canDeleteCart(cart)) {
    throw new Error("Chỉ được xóa hẳn giỏ hàng nháp. Đơn đã chốt phải giữ lại lịch sử.");
  }
  state.carts = state.carts.filter((cart) => cart.id !== cartId);
  if (state.activeCartId === cartId) {
    state.activeCartId = getDraftCarts()[0]?.id || null;
  }
  saveAndRenderAll(["customers", "carts"]);
}

async function checkoutCart(cartId) {
  const previousActiveCartId = state.activeCartId;
  state.activeCartId = cartId;
  try {
    return await checkoutActiveCart();
  } catch (error) {
    state.activeCartId = previousActiveCartId;
    throw error;
  }
}

async function commitCart(cartId) {
  const previousActiveCartId = state.activeCartId;
  state.activeCartId = cartId;
  try {
    return await commitActiveCart();
  } catch (error) {
    state.activeCartId = previousActiveCartId;
    throw error;
  }
}

async function shipCart(cartId, { shipDate = "" } = {}) {
  const previousActiveCartId = state.activeCartId;
  state.activeCartId = cartId;
  try {
    return await shipActiveCart({ shipDate });
  } catch (error) {
    state.activeCartId = previousActiveCartId;
    throw error;
  }
}

async function updateCartPaymentDetails(cartId, { paymentStatus = "paid", paidAmount = undefined, paidAt = "", paymentMethod = "", paymentNote = "" } = {}) {
  const payload = {
    cart_id: cartId,
    payment_status: paymentStatus,
    paid_at: paidAt || "",
    payment_method: paymentMethod || "",
    payment_note: paymentNote || "",
  };
  if (paidAmount !== undefined && paidAmount !== null && paidAmount !== "") {
    payload.paid_amount = Number(paidAmount);
  }
  const data = await apiRequest("/api/carts/payment", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  await refreshData();
  return data;
}

async function updatePurchasePaymentDetails(purchaseId, { paymentStatus = "paid", paidAmount = undefined, paidAt = "", paymentMethod = "", paymentNote = "" } = {}) {
  const purchase = state.purchases.find((entry) => entry.id === purchaseId) || null;
  const payload = {
    purchase_id: purchaseId,
    payment_status: paymentStatus,
    discount_amount: purchase?.discountAmount || purchase?.discount_amount || 0,
    paid_at: paidAt || "",
    payment_method: paymentMethod || "",
    payment_note: paymentNote || "",
  };
  if (paidAmount !== undefined && paidAmount !== null && paidAmount !== "") {
    payload.paid_amount = Number(paidAmount);
  }
  const data = await apiRequest("/api/purchases/payment", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  await refreshData();
  return data;
}

async function loadPaymentDebtsReport() {
  const data = await apiRequest("/api/reports/debts");
  state.paymentManagement.debtsData = data;
  return data;
}

async function requestOrderCancellation(cartId, reason) {
  const data = await apiRequest(`/api/orders/${encodeURIComponent(cartId)}/cancel-request`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  });
  await refreshData();
  return data;
}

async function requestPurchaseCancellation(purchaseId, reason) {
  const data = await apiRequest(`/api/purchases/${encodeURIComponent(purchaseId)}/cancel-request`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  });
  await refreshData();
  return data;
}

async function approveDocumentCancelRequest(requestId) {
  const data = await apiRequest(`/api/document-cancel-requests/${encodeURIComponent(requestId)}/approve`, {
    method: "POST",
    body: JSON.stringify({}),
  });
  await refreshData();
  return data;
}

async function rejectDocumentCancelRequest(requestId, reason) {
  const data = await apiRequest(`/api/document-cancel-requests/${encodeURIComponent(requestId)}/reject`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  });
  await refreshData();
  return data;
}

async function createQuickSaleDocument(payload) {
  const data = await apiRequest("/api/orders/quick-create", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  await refreshData();
  return data;
}

async function createQuickPurchaseDocument(payload) {
  const data = await apiRequest("/api/purchases/quick-create", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  await refreshData();
  return data;
}

function renameCustomer(customerId, newName) {
  return getEntityProductMutationHelpers().renameCustomer(customerId, newName);
}

function deleteCustomer(customerId) {
  return getEntityProductMutationHelpers().deleteCustomer(customerId);
}

function restoreCustomer(customerId) {
  return getEntityProductMutationHelpers().restoreCustomer(customerId);
}

function restoreSupplier(supplierId) {
  return getEntityProductMutationHelpers().restoreSupplier(supplierId);
}

function createPurchaseDraftIfMissing(options = {}) {
  return getPurchasesDomainHelpers().createPurchaseDraftIfMissing({
    preferredSupplierName: Object.prototype.hasOwnProperty.call(options, "preferredSupplierName")
      ? options.preferredSupplierName
      : "",
    sourceType: options.sourceType || "",
    sourceCode: options.sourceCode || "",
    sourceName: options.sourceName || "",
    preferBlankWhenActiveHasSupplier: options.preferBlankWhenActiveHasSupplier ?? true,
  });
}

function applySupplierToActiveDraft(supplierName, options = {}) {
  return getPurchasesDomainHelpers().applySupplierToActiveDraft(supplierName, options);
}

function getSupplierSuggestionsForPurchase(purchase) {
  return getPurchasesDomainHelpers().getSupplierSuggestionsForPurchase(purchase);
}

function maybeApplySupplierSuggestionToPurchase(purchaseId, productIds = []) {
  return getPurchasesDomainHelpers().maybeApplySupplierSuggestionToPurchase(purchaseId, productIds);
}

function repeatCompletedPurchase(purchaseId) {
  return getPurchasesDomainHelpers().repeatCompletedPurchase(purchaseId);
}

function deletePurchaseDraftLocally(purchaseId) {
  return getPurchasesDomainHelpers().deletePurchaseDraftLocally(purchaseId);
}

function isUnsavedEmptyDraftPurchase(purchase) {
  return getPurchasesDomainHelpers().isUnsavedEmptyDraftPurchase(purchase);
}

function updatePurchase(purchaseId, updater) {
  return getPurchasesDomainHelpers().updatePurchase(purchaseId, updater);
}

function repeatCompletedCart(cartId, options = {}) {
  return getSalesDomainHelpers().repeatCompletedCart(cartId, options);
}

function findDraftCartForCustomer(cart) {
  return getSalesDomainHelpers().findDraftCartForCustomer(cart);
}

function getDraftDemandByProductId() {
  return getSalesDomainHelpers().getDraftDemandByProductId();
}

function getCommittedDemandByProductId() {
  return getSalesDomainHelpers().getCommittedDemandByProductId();
}

function getPendingDemandByProductId() {
  return getSalesDomainHelpers().getPendingDemandByProductId();
}

function getIncomingPurchaseByProductId() {
  return getPurchasesDomainHelpers().getIncomingPurchaseByProductId();
}

function getPendingCartCountByProductId() {
  return getSalesDomainHelpers().getPendingCartCountByProductId();
}

function getDraftCartCountByProductId() {
  return getSalesDomainHelpers().getDraftCartCountByProductId();
}

function getCommittedCartCountByProductId() {
  return getSalesDomainHelpers().getCommittedCartCountByProductId();
}

function getOpenPurchaseCountByProductId() {
  return getPurchasesDomainHelpers().getOpenPurchaseCountByProductId();
}

function getPendingCartsForProduct(productId) {
  return getSalesDomainHelpers().getPendingCartsForProduct(productId);
}

function getDraftCartsForProduct(productId) {
  return getSalesDomainHelpers().getDraftCartsForProduct(productId);
}

function getCommittedCartsForProduct(productId) {
  return getSalesDomainHelpers().getCommittedCartsForProduct(productId);
}

function getOpenPurchasesForProduct(productId) {
  return getPurchasesDomainHelpers().getOpenPurchasesForProduct(productId);
}

function getOpenPurchaseSupplierConflictInsight(productId, options = {}) {
  return getPurchasesDomainHelpers().getOpenPurchaseSupplierConflictInsight(productId, options);
}

function getInventoryProductSignals(product, demandMaps, incomingMap) {
  return getInventoryDomainHelpers().getInventoryProductSignals(product, demandMaps, incomingMap);
}

function getPurchaseSuggestions() {
  const pendingDemand = getPendingDemandByProductId();
  return state.products
    .map((product) => {
      const demand = pendingDemand.get(product.id) || 0;
      const shortageFromOrders = Math.max(0, demand - Number(product.current_stock));
      const lowStockGap = Math.max(0, Number(product.low_stock_threshold) - Number(product.current_stock));
      const suggestedQuantity = Math.max(shortageFromOrders, lowStockGap);
      return {
        product,
        demand,
        shortageFromOrders,
        suggestedQuantity,
      };
    })
    .filter((entry) => entry.suggestedQuantity > 0 || entry.product.is_low_stock || entry.demand > 0);
}

function buildProcurementPlannerQuery(scope = state.procurementPlanner.scope) {
  const params = new URLSearchParams();
  const scopeType = String(scope?.type || "all").trim() || "all";
  const scopeCode = String(scope?.code || "").trim();
  params.set("scope", scopeType);
  if (scopeCode) {
    params.set("scope_code", scopeCode);
  }
  return params;
}

async function refreshProcurementPlanner(scope = state.procurementPlanner.scope) {
  const currentPlanner = state.procurementPlanner || {};
  const previousSelections = currentPlanner.selections || {};
  const previousExtraRows = Array.isArray(currentPlanner.extraRows)
    ? currentPlanner.extraRows
    : [];
  const previousExtraExpanded = Boolean(currentPlanner.extraExpanded);
  const previousExtraSearchTerm = String(currentPlanner.extraSearchTerm || "");
  const previousStartConflicts = Array.isArray(currentPlanner.startConflicts)
    ? currentPlanner.startConflicts
    : [];
  const previousReviewOpen = Boolean(currentPlanner.reviewOpen);
  const previousReviewPurchaseIds = Array.isArray(currentPlanner.reviewPurchaseIds)
    ? currentPlanner.reviewPurchaseIds
    : [];
  const previousReviewIndex = Number(currentPlanner.reviewIndex || 0);
  state.procurementPlanner.loading = true;
  renderProcurementPlanner();
  try {
    const payload = await apiRequest(`/api/procurement/planner?${buildProcurementPlannerQuery(scope).toString()}`);
    updateProcurementStatus({
      ...(payload.status || {}),
      config: payload.config,
      permissions: payload.permissions,
    });
    state.procurementPlanner = {
      rows: Array.isArray(payload.rows) ? payload.rows : [],
      scope: payload.scope || scope || { type: "all", code: "" },
      loading: false,
      selections: previousSelections,
      extraRows: previousExtraRows,
      extraExpanded: previousExtraExpanded,
      extraSearchTerm: previousExtraSearchTerm,
      startConflicts: previousStartConflicts,
      reviewOpen: previousReviewOpen,
      reviewPurchaseIds: previousReviewPurchaseIds,
      reviewIndex: previousReviewIndex,
    };
    renderProcurementPlanner();
    settlePendingSavingUiReleases();
    return payload;
  } catch (error) {
    state.procurementPlanner.loading = false;
    renderProcurementPlanner();
    throw error;
  }
}

function shouldRefreshProcurementBatchLockHeartbeat() {
  return Boolean(
    state.admin?.authenticated
    && state.activeMenu === "procurement-planner"
    && state.procurement?.mode === "batch"
    && state.procurement?.permissions?.isLockOwner
  );
}

async function refreshProcurementBatchLockHeartbeat() {
  if (!shouldRefreshProcurementBatchLockHeartbeat() || procurementLockHeartbeatInFlight) {
    return;
  }
  procurementLockHeartbeatInFlight = true;
  try {
    const payload = await apiRequest("/api/procurement/batch/refresh-lock", {
      method: "POST",
      body: JSON.stringify({}),
      sessionActivity: "active",
      showBusy: false,
    });
    procurementLockHeartbeatFailureNotified = false;
    updateProcurementStatus(payload);
  } catch (error) {
    if (!procurementLockHeartbeatFailureNotified && state.activeMenu === "procurement-planner") {
      showToast(`Không thể gia hạn khóa kỳ gom nhập: ${error.message}`, true);
      procurementLockHeartbeatFailureNotified = true;
    }
  } finally {
    procurementLockHeartbeatInFlight = false;
  }
}

function startProcurementLockHeartbeatLoop() {
  if (procurementLockHeartbeatTimer) {
    window.clearInterval(procurementLockHeartbeatTimer);
  }
  procurementLockHeartbeatTimer = window.setInterval(() => {
    void refreshProcurementBatchLockHeartbeat();
  }, PROCUREMENT_LOCK_HEARTBEAT_INTERVAL_MS);
}

async function openProcurementPlanner(scope = { type: "all", code: "" }) {
  state.procurementPlanner.scope = {
    type: String(scope.type || "all"),
    code: String(scope.code || ""),
  };
  switchMenu("procurement-planner");
  await refreshProcurementPlanner(state.procurementPlanner.scope);
}

function isProcurementBatchMode() {
  return state.procurement?.mode === "batch";
}

async function routeShortageToProcurementPlanner(cart, message) {
  await openProcurementPlanner({ type: "cart", code: String(cart?.id || "") });
  throw new Error(message || "Batch mode đang bật. Hãy xử lý nhập thiếu trong màn Xử lý nhập thiếu.");
}

function getProcurementSelection(productId) {
  const key = String(productId || "");
  if (!state.procurementPlanner.selections) {
    state.procurementPlanner.selections = {};
  }
  if (!state.procurementPlanner.selections[key]) {
    const row = state.procurementPlanner.rows.find((entry) => String(entry.product_id) === key) || {};
    state.procurementPlanner.selections[key] = {
      selected: false,
      supplierName: "",
      quantity: row.required_purchase ? String(row.required_purchase) : "",
      unitCost: row.unit_cost ? String(row.unit_cost) : "0",
      discountAmount: "0",
    };
  }
  return state.procurementPlanner.selections[key];
}

function normalizeProcurementSelectionDefaults() {
  const validKeys = new Set((state.procurementPlanner.rows || []).map((row) => String(row.product_id)));
  Object.keys(state.procurementPlanner.selections || {}).forEach((key) => {
    if (!validKeys.has(key)) {
      delete state.procurementPlanner.selections[key];
    }
  });
  (state.procurementPlanner.rows || []).forEach((row) => {
    const selection = getProcurementSelection(row.product_id);
    if (!selection.quantity) {
      selection.quantity = String(row.required_purchase || "");
    }
    if (!selection.unitCost) {
      selection.unitCost = String(row.unit_cost || 0);
    }
    if (!selection.discountAmount) {
      selection.discountAmount = "0";
    }
  });
  const seenExtraProductIds = new Set();
  state.procurementPlanner.extraRows = (Array.isArray(state.procurementPlanner.extraRows) ? state.procurementPlanner.extraRows : [])
    .filter((row) => {
      const productId = Number(row?.productId || 0);
      if (!productId || seenExtraProductIds.has(productId)) {
        return false;
      }
      const shortageRow = (state.procurementPlanner.rows || []).find((entry) => Number(entry.product_id) === productId);
      if (shortageRow && Number(shortageRow.required_purchase || 0) > 0) {
        return false;
      }
      const product = state.products.find((entry) => Number(entry.id) === productId);
      if (!product || isDeletedEntity(product)) {
        return false;
      }
      seenExtraProductIds.add(productId);
      return true;
    })
    .map((row) => {
      const product = state.products.find((entry) => Number(entry.id) === Number(row.productId));
      return {
        id: String(row.id || createId("procurement_extra")),
        productId: Number(row.productId || 0),
        productName: String(row.productName || product?.name || "").trim(),
        supplierName: String(row.supplierName || "").trim(),
        quantity: String(row.quantity || "1"),
        unitCost: String(row.unitCost ?? product?.price ?? 0),
        discountAmount: String(row.discountAmount ?? "0"),
        sourceNote: String(row.sourceNote || "Ngoài nhu cầu đơn").trim() || "Ngoài nhu cầu đơn",
      };
    });
  state.procurementPlanner.extraSearchTerm = String(state.procurementPlanner.extraSearchTerm || "");
}

function findActiveSupplierByName(name) {
  const normalized = normalizeText(name);
  if (!normalized) {
    return null;
  }
  return getActiveSuppliers().find((supplier) => normalizeText(supplier.name) === normalized) || null;
}

function getProcurementAssignedPurchaseIds() {
  const ids = (state.procurementPlanner.rows || [])
    .map((row) => row.assignment?.purchase_id || "")
    .filter(Boolean);
  return [...new Set(ids)];
}

function getProcurementReviewPurchaseIds() {
  const ids = state.procurementPlanner.reviewPurchaseIds?.length
    ? state.procurementPlanner.reviewPurchaseIds
    : getProcurementAssignedPurchaseIds();
  return ids.filter((id) => state.purchases.some((purchase) => purchase.id === id));
}

function getVisibleProcurementStartConflicts() {
  return (Array.isArray(state.procurementPlanner.startConflicts) ? state.procurementPlanner.startConflicts : [])
    .map((conflict) => {
      const purchaseIds = Array.isArray(conflict?.purchase_ids)
        ? conflict.purchase_ids.map((id) => String(id || "").trim()).filter(Boolean)
        : [];
      const purchaseCodes = Array.isArray(conflict?.purchase_codes)
        ? conflict.purchase_codes.map((code) => String(code || "").trim())
        : [];
      const purchases = purchaseIds.map((purchaseId, index) => {
        const entry = state.purchases.find((purchase) => purchase.id === purchaseId) || null;
        const purchaseCode = purchaseCodes[index] || entry?.code || purchaseId;
        const purchaseStatus = entry?.status || "";
        const isOpen = ["draft", "ordered"].includes(String(purchaseStatus || "").trim());
        return {
          id: purchaseId,
          code: purchaseCode,
          status: purchaseStatus,
          exists: Boolean(entry),
          isOpen,
        };
      });
      return {
        productId: String(conflict?.product_id || "").trim(),
        productName: String(conflict?.product_name || "").trim() || `SP #${String(conflict?.product_id || "").trim()}`,
        hasCartSourceOverlap: Boolean(conflict?.has_cart_source_overlap),
        purchases,
      };
    })
    .filter((conflict) => conflict.purchases.length > 1);
}

function beginSupplierCreateFromProcurement(supplierName) {
  const cleanName = String(supplierName || "").trim();
  state.pendingProcurementSupplierFlow = true;
  state.pendingProcurementSupplierName = cleanName;
  state.supplierSearchTerm = "";
  state.pagination.suppliers = 1;
  switchMenu("suppliers");
  supplierForm?.reset();
  state.editingSupplierFormId = null;
  supplierNameInput.value = cleanName;
  openSupplierForm({ focus: true });
  showToast("Hãy tạo nhà cung cấp mới. Lưu xong app sẽ quay lại màn Xử lý nhập thiếu.");
}

function clearPendingProcurementSupplierFlow() {
  state.pendingProcurementSupplierFlow = false;
  state.pendingProcurementSupplierName = "";
}

function getProductCurrentStock(product) {
  return Number(product?.currentStock ?? product?.current_stock ?? 0);
}

function getProcurementExtraRowByProductId(productId) {
  return (state.procurementPlanner.extraRows || []).find((row) => Number(row?.productId || 0) === Number(productId)) || null;
}

function removeProcurementExtraRowByProductId(productId) {
  state.procurementPlanner.extraRows = (state.procurementPlanner.extraRows || []).filter(
    (row) => Number(row?.productId || 0) !== Number(productId)
  );
}

function ensureProcurementExtraRowByProduct(product) {
  if (!product || isDeletedEntity(product)) {
    throw new Error("Không tìm thấy sản phẩm hợp lệ để thêm vào danh sách nhập.");
  }
  const productId = Number(product.id || 0);
  const existingRow = getProcurementExtraRowByProductId(productId);
  if (existingRow) {
    return existingRow;
  }
  const createdRow = {
    id: createId("procurement_extra"),
    productId,
    productName: String(product.name || "").trim(),
    supplierName: "",
    quantity: "1",
    unitCost: String(product.price ?? 0),
    discountAmount: "0",
    sourceNote: "Ngoài nhu cầu đơn",
  };
  state.procurementPlanner.extraRows = [
    ...(state.procurementPlanner.extraRows || []),
    createdRow,
  ];
  return createdRow;
}

function setProcurementExtraProductSelected(product, selected) {
  if (selected) {
    ensureProcurementExtraRowByProduct(product);
    state.procurementPlanner.extraExpanded = true;
    return;
  }
  removeProcurementExtraRowByProductId(product?.id || 0);
}

function buildProcurementExtraCandidateGroups() {
  const plannerRows = Array.isArray(state.procurementPlanner.rows) ? state.procurementPlanner.rows : [];
  const plannerProductIds = new Set(
    plannerRows
      .map((row) => Number(row?.product_id || 0))
      .filter((productId) => Number.isFinite(productId) && productId > 0)
  );
  const zeroNeedCandidates = plannerRows
    .filter((row) => Number(row?.required_purchase || 0) <= 0)
    .map((row) => {
      const productId = Number(row.product_id || 0);
      const product = state.products.find((entry) => Number(entry.id) === productId) || null;
      return {
        productId,
        productName: String(row.product_name || product?.name || "").trim(),
        unit: String(row.unit || product?.unit || "").trim(),
        currentStock: Number(row.current_stock || 0),
        incomingQuantity: Number(row.incoming_quantity || 0),
        requiredPurchase: Number(row.required_purchase || 0),
        sourceGroup: "zero-need",
      };
    });
  const otherCandidates = state.products
    .filter((product) => !isDeletedEntity(product) && !plannerProductIds.has(Number(product.id || 0)))
    .map((product) => ({
      productId: Number(product.id || 0),
      productName: String(product.name || "").trim(),
      unit: String(product.unit || "").trim(),
      currentStock: getProductCurrentStock(product),
      incomingQuantity: 0,
      requiredPurchase: 0,
      sourceGroup: "other",
    }));
  const compareByName = (left, right) => String(left.productName || "").localeCompare(String(right.productName || ""), "vi");
  zeroNeedCandidates.sort(compareByName);
  otherCandidates.sort(compareByName);
  return {
    zeroNeedCandidates,
    otherCandidates,
  };
}

function applyProcurementExtraSearchFilter() {
  if (!procurementExtraPanel || procurementExtraPanel.hidden) {
    return;
  }
  const filterTerm = normalizeText(state.procurementPlanner.extraSearchTerm || "");
  let visibleCount = 0;
  procurementExtraPanel.querySelectorAll("[data-procurement-extra-section]").forEach((section) => {
    let sectionVisibleCount = 0;
    section.querySelectorAll("[data-procurement-extra-candidate]").forEach((candidate) => {
      const candidateName = String(candidate.dataset.procurementExtraCandidateName || "");
      const isSelected = Boolean(candidate.querySelector("[data-procurement-extra-select]:checked"));
      const matches = isSelected || !filterTerm || candidateName.includes(filterTerm);
      candidate.hidden = !matches;
      if (matches) {
        sectionVisibleCount += 1;
        visibleCount += 1;
      }
    });
    const emptyState = section.querySelector("[data-procurement-extra-empty]");
    if (emptyState) {
      emptyState.hidden = sectionVisibleCount > 0 || !filterTerm;
    }
  });
  const globalEmptyState = procurementExtraPanel.querySelector("[data-procurement-extra-empty-global]");
  if (globalEmptyState) {
    globalEmptyState.hidden = visibleCount > 0 || !filterTerm;
  }
}

function renderProcurementPlannerPreservingScrollPosition() {
  const previousScrollX = window.scrollX || 0;
  const previousScrollY = window.scrollY || 0;
  renderProcurementPlanner();
  window.requestAnimationFrame(() => {
    window.scrollTo({
      left: previousScrollX,
      top: previousScrollY,
      behavior: "auto",
    });
  });
}

function getProcurementExtraRowSignals(extraRow) {
  const productId = Number(extraRow?.productId || 0);
  const shortageRow = (state.procurementPlanner.rows || []).find((row) => Number(row.product_id) === productId) || null;
  const externalOpenPurchases = getOpenPurchasesForProduct(productId).filter(
    (purchase) => String(purchase?.sourceType || purchase?.source_type || "").trim() !== "procurement_batch"
  );
  return {
    shortageRow,
    hasShortageRow: Boolean(shortageRow),
    externalOpenPurchases,
    hasExternalOpenPurchases: externalOpenPurchases.length > 0,
  };
}

function buildProcurementCreateLines() {
  const skipped = [];
  const lines = [];
  const rowsById = new Map((state.procurementPlanner.rows || []).map((row) => [String(row.product_id), row]));
  Object.entries(state.procurementPlanner.selections || {}).forEach(([productId, selection]) => {
    if (!selection?.selected) {
      return;
    }
    const row = rowsById.get(productId);
    if (!row || row.assignment) {
      return;
    }
    const supplierName = String(selection.supplierName || "").trim();
    if (!supplierName) {
      skipped.push(`${row.product_name}: chưa chọn NCC`);
      return;
    }
    const supplier = findActiveSupplierByName(supplierName);
    if (!supplier) {
      const shouldCreate = window.confirm(`NCC "${supplierName}" chưa có trong danh bạ.\n\nChọn OK để sang màn Nhà cung cấp tạo mới, lưu xong sẽ quay lại Xử lý nhập thiếu.`);
      if (shouldCreate) {
        beginSupplierCreateFromProcurement(supplierName);
        throw new Error("Đang chuyển sang màn Nhà cung cấp để tạo NCC mới.");
      }
      skipped.push(`${row.product_name}: NCC chưa có trong danh bạ`);
      return;
    }
    const quantity = Number(selection.quantity);
    const requiredPurchase = Number(row.required_purchase || 0);
    if (!Number.isFinite(quantity) || quantity <= 0) {
      skipped.push(`${row.product_name}: số lượng không hợp lệ`);
      return;
    }
    if (quantity < requiredPurchase) {
      skipped.push(`${row.product_name}: số lượng nhập chưa đáp ứng đủ yêu cầu`);
      return;
    }
    const unitCost = Number(selection.unitCost || 0);
    const discountAmount = Number(selection.discountAmount || 0);
    if (!Number.isFinite(unitCost) || unitCost < 0) {
      skipped.push(`${row.product_name}: giá nhập không hợp lệ`);
      return;
    }
    if (!Number.isFinite(discountAmount) || discountAmount < 0) {
      skipped.push(`${row.product_name}: giảm giá không hợp lệ`);
      return;
    }
    lines.push({
      product_id: Number(productId),
      supplier_name: supplier.name,
      quantity,
      unit_cost: unitCost,
      discount_amount: discountAmount,
      source_kind: "shortage",
    });
  });
  (state.procurementPlanner.extraRows || []).forEach((extraRow) => {
    const productId = Number(extraRow?.productId || 0);
    const product = state.products.find((entry) => Number(entry.id) === productId && !isDeletedEntity(entry));
    const productName = String(extraRow?.productName || product?.name || "").trim() || `SP #${productId}`;
    if (!productId || !product) {
      skipped.push(`${productName}: sản phẩm không còn hợp lệ`);
      return;
    }
    const supplierName = String(extraRow.supplierName || "").trim();
    if (!supplierName) {
      skipped.push(`${productName}: chưa chọn NCC`);
      return;
    }
    const supplier = findActiveSupplierByName(supplierName);
    if (!supplier) {
      const shouldCreate = window.confirm(`NCC "${supplierName}" chưa có trong danh bạ.\n\nChọn OK để sang màn Nhà cung cấp tạo mới, lưu xong sẽ quay lại Xử lý nhập thiếu.`);
      if (shouldCreate) {
        beginSupplierCreateFromProcurement(supplierName);
        throw new Error("Đang chuyển sang màn Nhà cung cấp để tạo NCC mới.");
      }
      skipped.push(`${productName}: NCC chưa có trong danh bạ`);
      return;
    }
    const quantity = Number(extraRow.quantity);
    const unitCost = Number(extraRow.unitCost || 0);
    const discountAmount = Number(extraRow.discountAmount || 0);
    if (!Number.isFinite(quantity) || quantity <= 0) {
      skipped.push(`${productName}: số lượng không hợp lệ`);
      return;
    }
    if (!Number.isFinite(unitCost) || unitCost < 0) {
      skipped.push(`${productName}: giá nhập không hợp lệ`);
      return;
    }
    if (!Number.isFinite(discountAmount) || discountAmount < 0) {
      skipped.push(`${productName}: giảm giá không hợp lệ`);
      return;
    }
    lines.push({
      product_id: productId,
      supplier_name: supplier.name,
      quantity,
      unit_cost: unitCost,
      discount_amount: discountAmount,
      source_kind: "extra",
      source_note: String(extraRow.sourceNote || "Ngoài nhu cầu đơn").trim() || "Ngoài nhu cầu đơn",
    });
  });
  return { lines, skipped };
}

function renderProcurementReviewPanel() {
  if (!procurementReviewPanel) {
    return;
  }
  const reviewIds = getProcurementReviewPurchaseIds();
  state.procurementPlanner.reviewPurchaseIds = reviewIds;
  if (!state.procurementPlanner.reviewOpen || !reviewIds.length) {
    procurementReviewPanel.hidden = true;
    procurementReviewPanel.innerHTML = "";
    return;
  }
  procurementReviewPanel.hidden = false;
  const activeSuppliers = getActiveSuppliers();
  procurementReviewPanel.innerHTML = `
    <div class="subheading">
      <div>
        <p class="panel-kicker">Review phiếu nhập batch</p>
        <h3>Đã tạo ${escapeHtml(String(reviewIds.length))} phiếu nhập</h3>
        <p class="panel-note">Hệ thống đã tự động gom nhóm theo NCC. Dưới đây là các phiếu vừa tạo.</p>
      </div>
      <div class="inline-menu-actions">
        <button type="button" class="ghost-button compact-button" data-procurement-review-action="back">Đóng Review</button>
      </div>
    </div>
    <div class="procurement-review-list stack-block">
      ${reviewIds.map((purchaseId, index) => {
    const purchase = state.purchases.find((entry) => entry.id === purchaseId);
    if (!purchase) return "";
    const purchaseTotal = (purchase.items || []).reduce(
      (sum, item) => sum + Number(item.quantity || 0) * Number(item.unitCost || item.unit_cost || 0),
      0
    );
    const currentSupplierName = String(purchase.supplierName || "").trim();
    const currentExists = activeSuppliers.some((s) => normalizeText(s.name) === normalizeText(currentSupplierName));
    const extraReviewOption = currentSupplierName && !currentExists
      ? `<option value="${escapeHtml(currentSupplierName)}" selected>${escapeHtml(currentSupplierName)} (Hiện tại)</option>`
      : "";
    return `
          <article class="report-card procurement-review-card" data-purchase-id="${escapeHtml(purchaseId)}">
            <div class="report-card-head">
              <strong>${escapeHtml(purchase.supplierName || "Phiếu nhập chưa có NCC")}</strong>
              <span class="status-pill draft">Tạm tính ${escapeHtml(formatCurrency(purchaseTotal))}</span>
            </div>
            <div class="procurement-review-grid">
              <label><span>Nhà cung cấp</span>
                <select data-procurement-review-field="supplier" data-purchase-id="${escapeHtml(purchaseId)}" class="form-select">
                  <option value="">-- Chọn nhà cung cấp --</option>
                  ${extraReviewOption}
                  ${activeSuppliers.map((s) => `<option value="${escapeHtml(s.name)}" ${normalizeText(s.name) === normalizeText(currentSupplierName) ? "selected" : ""}>${escapeHtml(s.name)}${s.phone ? ` - ${escapeHtml(s.phone)}` : ""}</option>`).join("")}
                </select>
              </label>
              <label><span>Giảm KM phiếu</span><input type="number" min="0" step="1000" value="${escapeHtml(purchase.discountAmount || 0)}" data-procurement-review-field="discount" data-purchase-id="${escapeHtml(purchaseId)}"></label>
              <label class="wide-field"><span>Ghi chú</span><input type="text" value="${escapeHtml(purchase.note || "")}" data-procurement-review-field="note" data-purchase-id="${escapeHtml(purchaseId)}"></label>
            </div>
            <div class="cart-items-list">
              ${(purchase.items || []).map((item) => {
      const linePriceAlerts = getPriceWarningAlerts({ purchasePrice: item.unitCost || item.unit_cost || 0 });
      return `
                <article class="cart-item">
                  <div class="cart-item-main">
                    <strong>${escapeHtml(item.productName)}</strong>
                    <span>${escapeHtml(item.unit || "")} ${renderPriceWarningMarkup(linePriceAlerts, "view")}</span>
                  </div>
                  <div data-price-warning-group data-price-warning-mode="edit">
                    <div class="procurement-review-grid">
                      <label><span>Số lượng</span><input type="number" min="0.01" step="0.01" value="${escapeHtml(item.quantity)}" data-procurement-item-field="quantity" data-purchase-id="${escapeHtml(purchaseId)}" data-item-id="${escapeHtml(item.id)}"></label>
                      <label data-price-warning-field="purchase"><span>Giá nhập</span><input type="number" min="0" step="1000" value="${escapeHtml(item.unitCost || item.unit_cost || 0)}" data-procurement-item-field="unitCost" data-purchase-id="${escapeHtml(purchaseId)}" data-item-id="${escapeHtml(item.id)}" data-price-warning-input="purchase"></label>
                    </div>
                    <div data-price-warning-host>${renderPriceWarningMarkup(linePriceAlerts, "edit")}</div>
                  </div>
                </article>
              `;
    }).join("")}
            </div>
            <div class="line-actions" style="margin-top: 12px; display: flex; gap: 8px;">
              <button type="button" class="ghost-button compact-button" data-procurement-review-action="open" data-purchase-id="${escapeHtml(purchaseId)}">Mở phiếu</button>
              <button type="button" class="primary-button compact-button" data-procurement-review-action="save" data-purchase-id="${escapeHtml(purchaseId)}">Lưu chi tiết phiếu này</button>
            </div>
          </article>
        `;
  }).join("")}
    </div>
  `;
}

function renderProcurementExtraPanel(canEditBatch) {
  if (!procurementExtraPanel) {
    return;
  }
  if (!canEditBatch) {
    procurementExtraPanel.hidden = true;
    procurementExtraPanel.innerHTML = "";
    return;
  }
  procurementExtraPanel.hidden = false;
  const activeSuppliers = getActiveSuppliers();
  const extraRows = Array.isArray(state.procurementPlanner.extraRows) ? state.procurementPlanner.extraRows : [];
  const bodyHidden = !state.procurementPlanner.extraExpanded;
  const extraSearchTerm = String(state.procurementPlanner.extraSearchTerm || "");
  const candidateGroups = buildProcurementExtraCandidateGroups();
  const selectedCount = extraRows.length;
  const renderCandidateSection = (title, note, candidates) => {
    if (!candidates.length) {
      return "";
    }
    return `
      <section class="stack-block" data-procurement-extra-section>
        <div class="subheading">
          <div>
            <h4>${escapeHtml(title)}</h4>
            <p class="panel-note">${escapeHtml(note)}</p>
          </div>
          <div class="cart-item-actions">
            <span class="pill">${escapeHtml(String(candidates.length))} SP</span>
          </div>
        </div>
        <div class="cart-items-list">
          ${candidates.map((candidate) => {
      const product = state.products.find((entry) => Number(entry.id) === Number(candidate.productId)) || null;
      const selectedRow = getProcurementExtraRowByProductId(candidate.productId);
      const signals = getProcurementExtraRowSignals(selectedRow || {
        productId: candidate.productId,
        productName: candidate.productName,
      });
      const isSelected = Boolean(selectedRow);
      const metaText = candidate.sourceGroup === "zero-need"
        ? `Tồn ${formatQuantity(candidate.currentStock)} ${candidate.unit} • Chờ nhập ${formatQuantity(candidate.incomingQuantity)} • Cần nhập ${formatQuantity(candidate.requiredPurchase)}`
        : `Tồn hiện tại ${formatQuantity(candidate.currentStock)} ${candidate.unit}`;
      const inputBlock = isSelected ? `
              <div data-price-warning-group data-price-warning-mode="edit">
                <div class="procurement-input-grid">
                  <label><span>Nhà cung cấp</span>
                    <select data-procurement-extra-field="supplierName" data-product-id="${escapeHtml(candidate.productId)}" class="form-select">
                      <option value="">-- Chọn nhà cung cấp --</option>
                      ${activeSuppliers.map((s) => `<option value="${escapeHtml(s.name)}" ${normalizeText(s.name) === normalizeText(selectedRow?.supplierName || "") ? "selected" : ""}>${escapeHtml(s.name)}${s.phone ? ` - ${escapeHtml(s.phone)}` : ""}</option>`).join("")}
                    </select>
                  </label>
                  <label><span>Số lượng</span><input type="number" min="0.01" step="0.01" value="${escapeHtml(selectedRow?.quantity || "1")}" data-procurement-extra-field="quantity" data-product-id="${escapeHtml(candidate.productId)}"></label>
                  <label class="desktop-only-field" data-price-warning-field="purchase"><span>Giá nhập</span><input type="number" min="0" step="1000" value="${escapeHtml(selectedRow?.unitCost || String(product?.price ?? 0))}" data-procurement-extra-field="unitCost" data-product-id="${escapeHtml(candidate.productId)}" data-price-warning-input="purchase"></label>
                  <label class="desktop-only-field"><span>Giảm KM</span><input type="number" min="0" step="1000" value="${escapeHtml(selectedRow?.discountAmount || "0")}" data-procurement-extra-field="discountAmount" data-product-id="${escapeHtml(candidate.productId)}"></label>
                  <label class="wide-field"><span>Ghi chú dòng</span><input type="text" value="${escapeHtml(selectedRow?.sourceNote || "Ngoài nhu cầu đơn")}" data-procurement-extra-field="sourceNote" data-product-id="${escapeHtml(candidate.productId)}"></label>
                </div>
                <div data-price-warning-host>${renderPriceWarningMarkup(getPriceWarningAlerts({ purchasePrice: selectedRow?.unitCost || String(product?.price ?? 0) }), "edit")}</div>
              </div>
            ` : "";
      return `
              <article class="cart-item-card" data-procurement-extra-candidate data-procurement-extra-candidate-name="${escapeHtml(normalizeText(candidate.productName))}" data-product-id="${escapeHtml(candidate.productId)}">
                <div class="cart-item-main">
                  <div>
                    <label class="toggle-inline">
                      <input type="checkbox" data-procurement-extra-select data-product-id="${escapeHtml(candidate.productId)}" ${isSelected ? "checked" : ""}>
                      <strong>${escapeHtml(candidate.productName)}</strong>
                    </label>
                    <p class="meta">${escapeHtml(metaText)}</p>
                  </div>
                  <div class="cart-item-actions">
                    <span class="pill draft">Ngoài nhu cầu đơn</span>
                  </div>
                </div>
                ${inputBlock}
                ${isSelected ? '<div class="cart-line-note">Dòng này không đến từ nhu cầu đơn, không tham gia tính cần nhập.</div>' : ""}
                ${isSelected && signals.hasExternalOpenPurchases ? `<article class="inline-alert warning">Mặt hàng này đang có phiếu nhập mở khác, cần kiểm tra trước khi tạo thêm.</article>` : ""}
                ${isSelected ? `
                  <div class="line-actions">
                    <button type="button" class="ghost-button compact-button" data-procurement-extra-action="remove" data-product-id="${escapeHtml(candidate.productId)}">Bỏ chọn</button>
                  </div>
                ` : ""}
              </article>
            `;
    }).join("")}
          <div class="empty-state" data-procurement-extra-empty hidden>Không có sản phẩm nào trong nhóm này khớp với từ khóa đang lọc.</div>
        </div>
      </section>
    `;
  };
  procurementExtraPanel.innerHTML = `
    <div class="subheading">
      <div>
        <p class="panel-kicker">Nhập thêm ngoài shortage</p>
        <h3>Chọn thêm sản phẩm khác</h3>
        <p class="panel-note">Ngoài các mặt hàng thiếu, người giữ khóa batch cũng có thể tick chọn nhanh thêm sản phẩm khác để gom nhập cùng kỳ.</p>
      </div>
      <div class="inline-menu-actions">
        ${selectedCount ? `<span class="pill">${escapeHtml(String(selectedCount))} dòng đã chọn</span>` : ""}
        <button type="button" class="ghost-button compact-button" data-procurement-extra-action="toggle">${bodyHidden ? "Mở" : "Thu gọn"}</button>
      </div>
    </div>
    <div ${bodyHidden ? "hidden" : ""}>
      <div class="procurement-input-grid">
        <label class="wide-field">
          <span>Tìm nhanh sản phẩm</span>
          <input type="text" value="${escapeHtml(extraSearchTerm)}" placeholder="Gõ tên để lọc danh sách thêm ngoài shortage" data-procurement-extra-input="searchTerm">
        </label>
      </div>
      <div class="cart-line-note">Các dòng dưới đây được đánh dấu là ngoài nhu cầu đơn, không tham gia tính Cần nhập của list shortage. Tick dòng nào thì dòng đó mới bung ô nhập nhanh.</div>
      ${renderCandidateSection(
    "Đang có trên planner nhưng Cần nhập = 0",
    "Nhóm này giúp xử lý nhanh các mặt hàng planner đang theo dõi nhưng hiện không còn nhu cầu nhập thực tế.",
    candidateGroups.zeroNeedCandidates
  )}
      ${renderCandidateSection(
    "Các sản phẩm còn lại ngoài planner",
    "Nhóm này hiển thị toàn bộ sản phẩm active chưa nằm trên planner shortage hiện tại để bạn gom nhập cùng kỳ.",
    candidateGroups.otherCandidates
  )}
      ${!candidateGroups.zeroNeedCandidates.length && !candidateGroups.otherCandidates.length ? '<div class="empty-state">Không còn sản phẩm active nào khả dụng để thêm ngoài shortage ở kỳ gom hiện tại.</div>' : ""}
      <div class="empty-state" data-procurement-extra-empty-global hidden>Không có sản phẩm nào khớp với từ khóa đang lọc.</div>
    </div>
  `;
  applyProcurementExtraSearchFilter();
}

function renderProcurementPlanner() {
  if (!procurementStatusPanel || !procurementPlannerList) {
    return;
  }
  normalizeProcurementSelectionDefaults();
  const procurement = state.procurement || {};
  const mode = procurement.mode === "batch" ? "batch" : "daily";
  const lock = procurement.lock || null;
  const permissions = procurement.permissions || {};
  const isOwner = Boolean(permissions.isLockOwner);
  const canManage = Boolean(permissions.canManageBatch);
  const canEditBatch = mode === "batch" && isOwner;
  const lockOwner = lock?.owner_username || "";
  const startConflicts = getVisibleProcurementStartConflicts();
  const statusClass = mode === "batch" ? "warning" : "draft";
  const lockText = mode === "batch"
    ? `Đang khóa bởi ${lockOwner || "không rõ"} đến ${formatDate(lock?.expires_at || lock?.expiresAt || "")}`
    : "Daily mode: vẫn xử lý nhanh theo từng đơn nếu policy cho phép.";
  const conflictMarkup = startConflicts.length ? `
    <div class="stack-block" data-procurement-start-conflicts>
      <div class="subheading">
        <div>
          <p class="panel-kicker">Conflict phiếu nhập mở</p>
          <h3>Cần dọn trước khi bắt đầu kỳ gom</h3>
          <p class="panel-note">Một sản phẩm đang bị cover bởi nhiều phiếu nhập mở. Bấm vào mã phiếu để mở và xử lý.</p>
        </div>
        <div class="inline-menu-actions">
          <button type="button" class="ghost-button compact-button" data-procurement-conflict-action="dismiss">Ẩn danh sách</button>
        </div>
      </div>
      ${startConflicts.map((conflict) => `
        <article class="cart-item-card">
          <div class="cart-item-main">
            <div>
              <strong>${escapeHtml(conflict.productName)}</strong>
              <p class="meta">${escapeHtml(conflict.hasCartSourceOverlap ? "Có chồng lấn với ít nhất một phiếu nguồn từ đơn hàng." : "Đang có nhiều phiếu draft/ordered cùng cover sản phẩm này.")}</p>
            </div>
            <div class="cart-item-actions">
              <span class="pill warning">${escapeHtml(String(conflict.purchases.length))} phiếu mở</span>
            </div>
          </div>
          <div class="cart-queue-list">
            ${conflict.purchases.map((purchase) => `
              <button
                type="button"
                class="ghost-button compact-button"
                data-procurement-conflict-action="open-purchase"
                data-purchase-id="${escapeHtml(purchase.id)}"
                ${!purchase.exists || !purchase.isOpen ? "disabled" : ""}
              >
                ${escapeHtml(`${purchase.code}${purchase.status ? ` · ${purchase.status}` : ""}`)}
              </button>
            `).join("")}
          </div>
        </article>
      `).join("")}
    </div>
  ` : "";

  procurementStatusPanel.className = `inline-alert ${statusClass}`;
  procurementStatusPanel.innerHTML = `
    <strong>${mode === "batch" ? "Batch mode" : "Daily mode"}</strong>
    <span>${escapeHtml(lockText)}</span>
    ${conflictMarkup}
  `;
  if (procurementStartBatchButton) {
    procurementStartBatchButton.disabled = !canManage || mode === "batch";
  }
  if (procurementFinishBatchButton) {
    procurementFinishBatchButton.disabled = !canManage || mode !== "batch" || (!isOwner && !state.admin?.isAdmin);
  }
  if (procurementRefreshButton) {
    procurementRefreshButton.disabled = Boolean(state.procurementPlanner.loading);
  }
  if (procurementCreateSelectedButton) {
    procurementCreateSelectedButton.disabled = !canEditBatch || Boolean(state.procurementPlanner.loading);
  }
  const reviewIds = getProcurementReviewPurchaseIds();
  if (procurementReviewButton) {
    procurementReviewButton.hidden = reviewIds.length === 0;
    procurementReviewButton.disabled = reviewIds.length === 0;
  }
  renderProcurementReviewPanel();
  renderProcurementExtraPanel(canEditBatch);
  syncPriceWarningGroups(procurementReviewPanel);
  syncPriceWarningGroups(procurementExtraPanel);
  const mergePanelMarkup = renderProcurementMergePanel();

  if (state.procurementPlanner.loading) {
    procurementPlannerList.innerHTML = `${mergePanelMarkup}<div class="empty-state">Đang tải dữ liệu xử lý nhập thiếu...</div>`;
    syncPriceWarningGroups(procurementPlannerList);
    return;
  }
  const rows = Array.isArray(state.procurementPlanner.rows) ? state.procurementPlanner.rows : [];
  const visibleRows = rows.filter((row) => Number(row.required_purchase || 0) > 0);
  if (!visibleRows.length) {
    procurementPlannerList.innerHTML = `${mergePanelMarkup}<div class="empty-state">Chưa có mặt hàng thiếu hoặc cần cảnh báo theo phạm vi hiện tại.</div>`;
    syncPriceWarningGroups(procurementPlannerList);
    return;
  }

  const activeSuppliers = getActiveSuppliers();
  procurementPlannerList.innerHTML = mergePanelMarkup + visibleRows.map((row) => {
    const assignment = row.assignment || null;
    const selection = getProcurementSelection(row.product_id);
    const isSelected = Boolean(selection.selected);
    const selectedQuantity = Number(selection.quantity || 0);
    const selectedForecast = Number((Number(row.current_stock || 0) + Number(row.incoming_quantity || 0) + selectedQuantity - Number(row.gross_demand || 0)).toFixed(2));
    const assignedLabel = assignment
      ? `Đã gán: ${assignment.supplier_name || "Chưa có NCC"} (${assignment.purchase_status || "draft"})`
      : "Chưa gán phiếu nhập";
    const warning = isSelected && selectedForecast < Number(row.low_stock_threshold || 0)
      ? `<span class="pill warning">Sau nhập vẫn dưới ngưỡng</span>`
      : "";
    const quantityWarning = isSelected && selectedQuantity < Number(row.required_purchase || 0)
      ? `<span class="pill warning">SL chưa đủ yêu cầu</span>`
      : "";
    const inputBlock = canEditBatch && isSelected && !assignment
      ? `
        <div data-price-warning-group data-price-warning-mode="edit">
          <div class="procurement-input-grid">
            <label><span>Nhà cung cấp</span>
              <select data-procurement-field="supplier" data-product-id="${escapeHtml(row.product_id)}" class="form-select">
                <option value="">-- Chọn nhà cung cấp --</option>
                ${activeSuppliers.map((s) => `<option value="${escapeHtml(s.name)}" ${normalizeText(s.name) === normalizeText(selection.supplierName || "") ? "selected" : ""}>${escapeHtml(s.name)}${s.phone ? ` - ${escapeHtml(s.phone)}` : ""}</option>`).join("")}
              </select>
            </label>
            <label><span>Số lượng</span><input type="number" min="0.01" step="0.01" value="${escapeHtml(selection.quantity || row.required_purchase || "")}" data-procurement-field="quantity" data-product-id="${escapeHtml(row.product_id)}"></label>
            <label class="desktop-only-field" data-price-warning-field="purchase"><span>Giá nhập</span><input type="number" min="0" step="1000" value="${escapeHtml(selection.unitCost || row.unit_cost || 0)}" data-procurement-field="unitCost" data-product-id="${escapeHtml(row.product_id)}" data-price-warning-input="purchase"></label>
            <label class="desktop-only-field"><span>Giảm KM</span><input type="number" min="0" step="1000" value="${escapeHtml(selection.discountAmount || 0)}" data-procurement-field="discountAmount" data-product-id="${escapeHtml(row.product_id)}"></label>
          </div>
          <div data-price-warning-host>${renderPriceWarningMarkup(getPriceWarningAlerts({ purchasePrice: selection.unitCost || row.unit_cost || 0 }), "edit")}</div>
        </div>
      `
      : "";
    return `
      <article class="cart-item-card">
        <div class="cart-item-main">
          <div>
            <label class="toggle-inline">
              <input type="checkbox" data-procurement-action="toggle-row" data-product-id="${escapeHtml(row.product_id)}" ${isSelected ? "checked" : ""} ${!canEditBatch || assignment || Number(row.required_purchase || 0) <= 0 ? "disabled" : ""}>
              <strong>${escapeHtml(row.product_name)}</strong>
            </label>
            <p class="meta">${escapeHtml(assignedLabel)}</p>
          </div>
          <div class="cart-item-actions">${warning}${quantityWarning}</div>
        </div>
        ${inputBlock}
        <div class="cart-line-note">
          Tồn ${escapeHtml(formatQuantity(row.current_stock))} ${escapeHtml(row.unit)}
          • Chốt ${escapeHtml(formatQuantity(row.committed_demand))}
          • Nháp ${escapeHtml(formatQuantity(row.draft_demand))}
          • Chờ nhập ${escapeHtml(formatQuantity(row.incoming_quantity))}
          • Cần nhập ${escapeHtml(formatQuantity(row.required_purchase))}
          • Dự kiến còn ${escapeHtml(formatQuantity(row.forecast_after_purchase))}
        </div>
      </article>
    `;
  }).join("");
  syncPriceWarningGroups(procurementPlannerList);
}

function addSuggestionToPurchase(productId, quantity, unitCost) {
  return getPurchasesDomainHelpers().addSuggestionToPurchase(productId, quantity, unitCost);
}

function getSourcePurchaseForCart(cart) {
  const sourceType = "cart";
  const sourceCode = String(cart?.id || "").trim();
  if (!sourceCode) {
    return null;
  }
  return state.purchases.find(
    (entry) =>
      ["draft", "ordered"].includes(String(entry.status || "").trim()) &&
      String(entry.sourceType || entry.source_type || "").trim() === sourceType &&
      String(entry.sourceCode || entry.source_code || "").trim() === sourceCode
  ) || null;
}

function getOpenIncomingQuantityForProduct(productId, excludePurchaseId = "") {
  return Number(getOpenPurchasesForProduct(productId).reduce((sum, purchase) => {
    if (excludePurchaseId && purchase.id === excludePurchaseId) {
      return sum;
    }
    const incoming = Array.isArray(purchase.items)
      ? purchase.items.reduce(
        (itemSum, item) => itemSum + (Number(item.productId) === Number(productId) ? Number(item.quantity || 0) : 0),
        0
      )
      : 0;
    return sum + incoming;
  }, 0).toFixed(2));
}

function getOrderedIncomingQuantityForProduct(productId, excludePurchaseId = "") {
  return Number(getOpenPurchasesForProduct(productId).reduce((sum, purchase) => {
    if (purchase.status !== "ordered") {
      return sum;
    }
    if (excludePurchaseId && purchase.id === excludePurchaseId) {
      return sum;
    }
    const incoming = Array.isArray(purchase.items)
      ? purchase.items.reduce(
        (itemSum, item) => itemSum + (Number(item.productId) === Number(productId) ? Number(item.quantity || 0) : 0),
        0
      )
      : 0;
    return sum + incoming;
  }, 0).toFixed(2));
}

function getCartShortagePlan(cart) {
  const sourcePurchase = getSourcePurchaseForCart(cart);
  return getCartShortages(cart)
    .filter((entry) => entry.shortage > 0 && entry.product)
    .map((entry) => {
      const incomingQuantity = getOpenIncomingQuantityForProduct(entry.product.id);
      const otherIncomingQuantity = getOpenIncomingQuantityForProduct(entry.product.id, sourcePurchase?.id || "");
      const requiredFromSource = Math.max(0, Number((entry.shortage - otherIncomingQuantity).toFixed(2)));
      return {
        ...entry,
        incomingQuantity,
        otherIncomingQuantity,
        requiredFromSource,
      };
    });
}

function getProcurementRelatedMergeDocuments() {
  const documents = [];
  const pushDocument = (entry) => {
    if (!entry?.key) {
      return;
    }
    if (documents.some((document) => document.key === entry.key)) {
      return;
    }
    documents.push(entry);
  };

  getProcurementReviewPurchaseIds().forEach((purchaseId) => {
    const purchase = state.purchases.find((entry) => entry.id === purchaseId) || null;
    if (!canMergePurchase(purchase)) {
      return;
    }
    pushDocument({
      key: `purchase:${purchase.id}`,
      kind: "purchase",
      id: purchase.id,
      label: purchase.receiptCode || purchase.supplierName || purchase.id,
      meta: purchase.supplierName || "Phiếu nhập",
      statusLabel: purchase.status === "ordered" ? "Đã đặt" : "Nháp",
      statusClass: purchase.status === "ordered" ? "draft" : "warning",
    });
  });

  if (String(state.procurementPlanner.scope?.type || "") === "cart") {
    const sourceCart = getCartById(state.procurementPlanner.scope?.code || "");
    const customerNameKey = normalizeText(String(sourceCart?.customerName || "").trim());
    if (canMergeCart(sourceCart)) {
      pushDocument({
        key: `cart:${sourceCart.id}`,
        kind: "sales",
        id: sourceCart.id,
        label: sourceCart.orderCode || sourceCart.customerName || sourceCart.id,
        meta: sourceCart.customerName || "Đơn hàng",
        statusLabel: sourceCart.status === "committed" ? "Chốt đơn" : "Nháp",
        statusClass: sourceCart.status === "committed" ? "warning" : "draft",
      });
    }
    state.carts.forEach((cart) => {
      if (!canMergeCart(cart) || !customerNameKey || normalizeText(String(cart.customerName || "").trim()) !== customerNameKey) {
        return;
      }
      pushDocument({
        key: `cart:${cart.id}`,
        kind: "sales",
        id: cart.id,
        label: cart.orderCode || cart.customerName || cart.id,
        meta: cart.customerName || "Đơn hàng",
        statusLabel: cart.status === "committed" ? "Chốt đơn" : "Nháp",
        statusClass: cart.status === "committed" ? "warning" : "draft",
      });
    });
    const shortagePlan = sourceCart ? getCartShortagePlan(sourceCart) : [];
    const relatedPurchaseIds = new Set();
    shortagePlan.forEach((entry) => {
      getOpenPurchasesForProduct(entry.product?.id || entry.item?.productId || 0).forEach((purchase) => {
        if (canMergePurchase(purchase)) {
          relatedPurchaseIds.add(purchase.id);
        }
      });
    });
    [...relatedPurchaseIds].forEach((purchaseId) => {
      const purchase = state.purchases.find((entry) => entry.id === purchaseId) || null;
      if (!canMergePurchase(purchase)) {
        return;
      }
      pushDocument({
        key: `purchase:${purchase.id}`,
        kind: "purchase",
        id: purchase.id,
        label: purchase.receiptCode || purchase.supplierName || purchase.id,
        meta: purchase.supplierName || "Phiếu nhập",
        statusLabel: purchase.status === "ordered" ? "Đã đặt" : "Nháp",
        statusClass: purchase.status === "ordered" ? "draft" : "warning",
      });
    });
  }

  return documents;
}

function clearProcurementMergeSelection() {
  state.procurementPlanner.mergeSelectionKeys = [];
}

function toggleProcurementMergeSelection(documentKey, checked) {
  const selectedKeys = new Set((Array.isArray(state.procurementPlanner.mergeSelectionKeys) ? state.procurementPlanner.mergeSelectionKeys : []).map((key) => String(key || "").trim()).filter(Boolean));
  const cleanKey = String(documentKey || "").trim();
  if (!cleanKey) {
    return;
  }
  if (checked) {
    selectedKeys.add(cleanKey);
  } else {
    selectedKeys.delete(cleanKey);
  }
  state.procurementPlanner.mergeSelectionKeys = [...selectedKeys];
}

function renderProcurementMergePanel() {
  const documents = getProcurementRelatedMergeDocuments();
  if (!documents.length) {
    clearProcurementMergeSelection();
    return "";
  }
  const selectedKeys = (Array.isArray(state.procurementPlanner.mergeSelectionKeys) ? state.procurementPlanner.mergeSelectionKeys : [])
    .filter((key) => documents.some((document) => document.key === key));
  state.procurementPlanner.mergeSelectionKeys = selectedKeys;
  return `
    <article class="inline-alert warning" data-procurement-merge-panel>
      <div class="queue-header">
        <strong>Phiếu liên quan có thể gộp</strong>
        <span>${escapeHtml(String(documents.length))} phiếu mở</span>
      </div>
      <p class="panel-note">Chọn từ 2 phiếu trở lên rồi bấm Gộp đơn. App sẽ chặn nếu lẫn phiếu nhập với phiếu xuất hoặc không cùng NCC/KH.</p>
      <div class="document-detail-items">
        ${documents.map((document) => `
          <article class="document-detail-item">
            <div class="document-detail-item-head">
              <label class="toggle-inline">
                <input type="checkbox" data-procurement-merge-action="toggle" data-document-key="${escapeHtml(document.key)}" ${selectedKeys.includes(document.key) ? "checked" : ""}>
                <strong>${escapeHtml(document.label)}</strong>
              </label>
              <span class="status-pill ${escapeHtml(document.statusClass)}">${escapeHtml(document.statusLabel)}</span>
            </div>
            <div class="document-detail-item-meta">
              <span>${escapeHtml(document.kind === "purchase" ? "Phiếu nhập" : "Phiếu xuất")}</span>
              <span>${escapeHtml(document.meta)}</span>
            </div>
          </article>
        `).join("")}
      </div>
      <div class="line-actions">
        ${selectedKeys.length >= 2 ? '<button type="button" class="primary-button compact-button" data-procurement-merge-action="start">Gộp đơn</button>' : ""}
        ${selectedKeys.length ? '<button type="button" class="ghost-button compact-button" data-procurement-merge-action="clear">Bỏ chọn</button>' : ""}
      </div>
    </article>
  `;
}

function startProcurementMergePreview() {
  const selectedKeys = (Array.isArray(state.procurementPlanner.mergeSelectionKeys) ? state.procurementPlanner.mergeSelectionKeys : []).map((key) => String(key || "").trim()).filter(Boolean);
  if (selectedKeys.length < 2) {
    throw new Error("Cần chọn ít nhất 2 phiếu để gộp.");
  }
  const documentGroups = selectedKeys.reduce((groups, key) => {
    const [kind, id] = key.split(":");
    if (!kind || !id) {
      return groups;
    }
    groups[kind] = groups[kind] || [];
    groups[kind].push(id);
    return groups;
  }, {});
  const kinds = Object.keys(documentGroups);
  if (kinds.length > 1) {
    throw new Error("Không gộp lẫn phiếu nhập và phiếu xuất trong cùng một lần thao tác.");
  }
  if (documentGroups.purchase?.length) {
    startPurchaseMergePreview(documentGroups.purchase, { sourceMenu: "procurement-planner" });
    switchMenu("purchases");
    saveAndRenderAll();
    focusPurchasePanel();
    showToast("Đã chuyển sang màn gộp phiếu nhập để rà lại trước khi gộp.");
    return;
  }
  if (documentGroups.sales?.length) {
    startCartMergePreview(documentGroups.sales, { sourceMenu: "procurement-planner" });
    switchMenu("create-order");
    saveAndRenderAll();
    focusActiveCartPanel();
    showToast("Đã chuyển sang màn gộp phiếu xuất để rà lại trước khi gộp.");
    return;
  }
  throw new Error("Không có phiếu hợp lệ để gộp.");
}

function formatShortagePlanLine(entry) {
  const productName = entry.product?.name || entry.item.productName;
  const shortageText = `${productName} thiếu ${formatQuantity(entry.shortage)}`;
  if (entry.incomingQuantity > 0 && entry.requiredFromSource > 0) {
    return `${shortageText}, đang chờ nhập ${formatQuantity(entry.incomingQuantity)}, cần bù thêm ${formatQuantity(entry.requiredFromSource)}`;
  }
  if (entry.incomingQuantity > 0) {
    return `${shortageText}, đang chờ nhập ${formatQuantity(entry.incomingQuantity)}`;
  }
  return shortageText;
}

function openRelatedPurchasesForShortagePlan(cart, shortagePlan) {
  const sourcePurchase = getSourcePurchaseForCart(cart);
  const relatedPurchases = shortagePlan.reduce((map, entry) => {
    getOpenPurchasesForProduct(entry.product?.id || entry.item.productId).forEach((purchase) => {
      map.set(purchase.id, purchase);
    });
    return map;
  }, new Map());

  const preferredPurchase = sourcePurchase && relatedPurchases.has(sourcePurchase.id)
    ? sourcePurchase
    : relatedPurchases.size === 1
      ? Array.from(relatedPurchases.values())[0]
      : null;

  state.purchaseSearchTerm = shortagePlan[0]?.product?.name || shortagePlan[0]?.item?.productName || "";
  purchaseSearchInput.value = state.purchaseSearchTerm;
  state.pagination.purchaseSuggestions = 1;
  state.pagination.purchaseOrders = 1;

  if (preferredPurchase) {
    setActivePurchase(preferredPurchase.id);
    switchMenu("purchases");
    focusPurchasePanel();
    return;
  }

  switchMenu("purchases");
  renderPurchaseSuggestions();
  renderPurchaseOrders();
  focusPurchaseOrders();
}

function createPurchaseSuggestionFromCart(cart, shortagePlan = null) {
  const shortages = Array.isArray(shortagePlan)
    ? shortagePlan.filter((entry) => entry.requiredFromSource > 0 && entry.product)
    : getCartShortagePlan(cart).filter((entry) => entry.requiredFromSource > 0 && entry.product);

  if (!shortages.length) {
    return false;
  }

  const sourceType = "cart";
  const sourceCode = String(cart.id || "").trim();
  const sourceName = String(cart.customerName || "").trim();
  let purchase = state.purchases.find(
    (entry) =>
      entry.id === state.activePurchaseId &&
      entry.status === "draft" &&
      !String(entry.supplierName || "").trim() &&
      String(entry.sourceType || entry.source_type || "").trim() === sourceType &&
      String(entry.sourceCode || entry.source_code || "").trim() === sourceCode
  ) || getPurchasesDomainHelpers().findUnsuppliedDraftPurchaseBySource(sourceType, sourceCode);
  if (!purchase) {
    purchase = getPurchasesDomainHelpers().buildDraftPurchase({
      supplierName: "",
      note: "",
      sourceType,
      sourceCode,
      sourceName,
      items: [],
    });
    state.purchasePanelCollapsed = mobileQuery.matches;
  }
  const updatedPurchase = updatePurchase(purchase.id, (currentPurchase) => {
    const nextItems = [...currentPurchase.items];
    shortages.forEach(({ product, requiredFromSource }) => {
      const existing = nextItems.find((entry) => entry.productId === product.id);
      const targetQuantity = Number(requiredFromSource || 0);
      if (targetQuantity <= 0) {
        return;
      }
      if (existing) {
        existing.quantity = Number(Math.max(Number(existing.quantity || 0), targetQuantity).toFixed(2));
        existing.unitCost = Number(existing.unitCost ?? product.price ?? 0);
      } else {
        nextItems.push({
          id: createId("purchase_item"),
          productId: product.id,
          productName: product.name,
          unit: product.unit,
          quantity: targetQuantity,
          unitCost: product.price,
        });
      }
    });
    return {
      supplierName: purchaseSupplierInput?.value?.trim() || currentPurchase.supplierName,
      note: currentPurchase.note || "",
      sourceType,
      sourceCode,
      sourceName: currentPurchase.sourceName || sourceName,
      items: nextItems,
    };
  });

  state.activePurchaseId = purchase.id;
  const supplierSuggestion = maybeApplySupplierSuggestionToPurchase(
    updatedPurchase.id,
    shortages.map((entry) => entry.product?.id)
  );
  state.purchaseDetailExpanded = false;
  saveAndRenderAll(["purchases"]);
  return { created: true, supplierSuggestion };
}

function getCartCommitPurchaseShortagePlan(cart) {
  return getCartCommitShortages(cart)
    .filter((entry) => entry.shortage > 0 && entry.product)
    .map((entry) => {
      const incomingQuantity = getOpenIncomingQuantityForProduct(entry.product.id);
      const orderedIncomingQuantity = Number(entry.orderedIncomingQuantity || 0);
      const draftIncomingQuantity = Math.max(0, Number((incomingQuantity - orderedIncomingQuantity).toFixed(2)));
      return {
        ...entry,
        incomingQuantity,
        orderedIncomingQuantity,
        draftIncomingQuantity,
        otherIncomingQuantity: incomingQuantity,
        requiredFromSource: Math.max(0, Number((entry.shortage - draftIncomingQuantity).toFixed(2))),
      };
    });
}

function getCartShortages(cart) {
  return cart.items
    .map((item) => {
      const product = getProductById(item.productId);
      const shortage = Math.max(0, Number(item.quantity) - Number(product?.current_stock || 0));
      return {
        item,
        product,
        shortage,
      };
    });
}

function getCommittedReservedQuantityForProduct(productId, excludeCartId = "") {
  return Number(getCommittedCarts().reduce((sum, cart) => {
    if (excludeCartId && cart.id === excludeCartId) {
      return sum;
    }
    const reserved = Array.isArray(cart.items)
      ? cart.items.reduce(
        (itemSum, item) => itemSum + (Number(item.productId) === Number(productId) ? Number(item.quantity || 0) : 0),
        0
      )
      : 0;
    return sum + reserved;
  }, 0).toFixed(2));
}

function getCartCommitShortages(cart) {
  return cart.items
    .map((item) => {
      const product = getProductById(item.productId);
      const reservedByCommitted = getCommittedReservedQuantityForProduct(item.productId);
      const availableQuantity = Math.max(0, Number(product?.current_stock || 0) - reservedByCommitted);
      const orderedIncomingQuantity = getOrderedIncomingQuantityForProduct(item.productId);
      const commitAvailableQuantity = Math.max(0, availableQuantity + orderedIncomingQuantity);
      const shortage = Math.max(0, Number(item.quantity) - commitAvailableQuantity);
      return {
        item,
        product,
        shortage,
        availableQuantity,
        reservedByCommitted,
        orderedIncomingQuantity,
        commitAvailableQuantity,
      };
    });
}

async function routeBulkOrderShortagesFromResult(result) {
  const rows = Array.isArray(result?.results) ? result.results : [];
  const failedCartIds = [...new Set(rows
    .filter((entry) => entry?.status === "failed" && String(entry?.cart_id || "").trim())
    .map((entry) => String(entry.cart_id || "").trim()))];
  const failedCarts = failedCartIds
    .map((cartId) => getCartById(cartId))
    .filter(Boolean);
  if (!failedCarts.length) {
    throw new Error("Không tìm thấy đơn thiếu hàng để chuyển sang xử lý nhập.");
  }

  if (isProcurementBatchMode()) {
    await openProcurementPlanner(
      failedCarts.length === 1
        ? { type: "cart", code: String(failedCarts[0].id || "") }
        : { type: "all", code: "" }
    );
    return {
      targetMenu: "procurement-planner",
      handledCount: failedCarts.length,
    };
  }

  let createdOrUpdatedCount = 0;
  let openedExistingCount = 0;
  let openedExisting = false;
  failedCarts.forEach((cart) => {
    const shortagePlan = getCartCommitPurchaseShortagePlan(cart);
    if (!shortagePlan.length) {
      return;
    }
    const hasEnoughDraftCoverage = shortagePlan.every((entry) => entry.draftIncomingQuantity >= entry.shortage);
    if (hasEnoughDraftCoverage && !openedExisting) {
      openRelatedPurchasesForShortagePlan(cart, shortagePlan);
      openedExisting = true;
      openedExistingCount += 1;
      return;
    }
    const created = createPurchaseSuggestionFromCart(cart, shortagePlan);
    if (created) {
      createdOrUpdatedCount += 1;
    }
  });

  if (!createdOrUpdatedCount && !openedExistingCount) {
    throw new Error("Không tìm thấy phần thiếu cần xử lý thêm qua phiếu nhập.");
  }

  if (!openedExisting) {
    switchMenu("purchases");
    focusPurchasePanel();
  }
  return {
    targetMenu: "purchases",
    handledCount: createdOrUpdatedCount + openedExistingCount,
  };
}

function setQuickPanelCollapsed(collapsed) {
  if (quickPanel.hidden) {
    return;
  }

  quickPanel.classList.toggle("is-collapsed", collapsed);
  quickPanelToggle.setAttribute("aria-expanded", collapsed ? "false" : "true");
  quickPanelToggle.textContent = collapsed ? "Mở nhanh" : "Thu gọn";
}

function openQuickPanel() {
  if (quickPanel.hidden) {
    return;
  }
  setQuickPanelCollapsed(false);
}

function hasAdminPermission(permissionName) {
  const cleanPermissionName = String(permissionName || "").trim();
  if (!cleanPermissionName) {
    return Boolean(state.admin?.isAdmin);
  }
  const permissions = new Set((state.admin?.permissions || []).map((entry) => String(entry || "").trim()));
  return Boolean(state.admin?.isAdmin || permissions.has(cleanPermissionName));
}

function getDocumentCancelRequestsFor(documentType, documentId) {
  const cleanDocumentType = String(documentType || "").trim();
  const cleanDocumentId = String(documentId || "").trim();
  return (state.documentCancelRequests || [])
    .filter((entry) => String(entry?.document_type || "").trim() === cleanDocumentType && String(entry?.document_id || "").trim() === cleanDocumentId)
    .sort((left, right) => String(right?.created_at || "").localeCompare(String(left?.created_at || "")));
}

function getLatestDocumentCancelRequest(documentType, documentId) {
  return getDocumentCancelRequestsFor(documentType, documentId)[0] || null;
}

function getPendingDocumentCancelRequest(documentType, documentId) {
  return getDocumentCancelRequestsFor(documentType, documentId).find((entry) => String(entry?.status || "").trim() === "pending_approval") || null;
}

function canApproveDocumentCancelRequests() {
  return hasAdminPermission("document_cancel_approve");
}

function canAdjustInventoryDirectly() {
  return hasAdminPermission("inventory_adjust_manage");
}

function shouldPrioritizeInventoryQuickPanel() {
  return state.activeMenu === "inventory"
    && canAdjustInventoryDirectly()
    && window.matchMedia("(max-width: 1100px)").matches;
}

function maybeAutoOpenInventoryQuickPanel() {
  if (!shouldPrioritizeInventoryQuickPanel()) {
    state.inventoryQuickPanelAutoOpened = false;
    return;
  }
  if (state.inventoryQuickPanelAutoOpened) {
    return;
  }
  openQuickPanel();
  state.inventoryQuickPanelAutoOpened = true;
}

function renderInventoryDirectEditAccess() {
  getInventoryUi().renderInventoryDirectEditAccess();
}

function applyMobileCollapsedDefaults() {
  state.menuCollapsed = true;
  if (!mobileQuery.matches) {
    state.activeCartPanelCollapsed = false;
    state.purchasePanelCollapsed = false;
    state.productFormCollapsed = false;
    state.productHistoryCollapsed = false;
    state.reportFiltersCollapsed = false;
    return;
  }
  state.activeCartPanelCollapsed = true;
  state.purchasePanelCollapsed = true;
  state.productFormCollapsed = true;
  state.productHistoryCollapsed = true;
  state.reportFiltersCollapsed = true;
}

function showToast(message, isError = false) {
  toast.textContent = message;
  toast.hidden = false;
  toast.classList.toggle("error", isError);
  clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => {
    toast.hidden = true;
  }, 3200);
}

function getSyncCollectionLabel(stateKey = "") {
  const labels = {
    customers: "khách hàng",
    suppliers: "nhà cung cấp",
    carts: "giỏ hàng / đơn hàng",
    purchases: "phiếu nhập",
  };
  return labels[stateKey] || "dữ liệu đồng bộ";
}

function resolveAppUrl(path) {
  const rawPath = String(path || "").trim();
  if (!rawPath) {
    return APP_ROOT_URL.toString();
  }
  if (/^[a-zA-Z][a-zA-Z\d+.-]*:/.test(rawPath) || rawPath.startsWith("//")) {
    return rawPath;
  }
  return new URL(rawPath.replace(/^\/+/, ""), APP_ROOT_URL).toString();
}

async function apiRequest(path, options = {}) {
  const {
    headers: customHeaders = {},
    sessionActivity = "active",
    showBusy,
    deferBusyRelease,
    ...fetchOptions
  } = options;
  const method = String(fetchOptions.method || "GET").trim().toUpperCase() || "GET";
  const shouldShowBusy = typeof showBusy === "boolean"
    ? showBusy
    : !["GET", "HEAD", "OPTIONS"].includes(method);
  const shouldDeferBusyRelease = shouldShowBusy && (
    typeof deferBusyRelease === "boolean"
      ? deferBusyRelease
      : !["GET", "HEAD", "OPTIONS"].includes(method)
  );
  let releaseBusyUi = shouldShowBusy ? beginSavingUi() : null;
  try {
    const response = await fetch(resolveAppUrl(path), {
      headers: {
        "Content-Type": "application/json",
        "X-Session-Activity": sessionActivity,
        ...customHeaders,
      },
      ...fetchOptions,
    });

    const data = await response.json();
    if (!response.ok) {
      if (response.status === 401 && state.admin?.enableLogin) {
        redirectToLoginScreen({
          rememberMenu: true,
          message: data?.session_expired ? "" : "Cần đăng nhập để sử dụng hệ thống.",
        });
      }
      const error = new Error(data.error || "Có lỗi xảy ra.");
      error.status = response.status;
      error.payload = data;
      throw error;
    }

    if (releaseBusyUi) {
      if (shouldDeferBusyRelease) {
        queuePendingSavingUiRelease(releaseBusyUi);
      } else {
        releaseBusyUi();
      }
      releaseBusyUi = null;
    }

    return data;
  } catch (error) {
    if (releaseBusyUi) {
      releaseBusyUi();
      releaseBusyUi = null;
    }
    throw error;
  }
}

async function refreshSessionStatus({ sessionActivity = "passive", initialBootstrap = false } = {}) {
  // #Issue173: Tái sử dụng session đã lấy từ bootstrap.js lúc khởi động để tránh gọi 2 lần liên tiếp
  let payload = null;
  if (initialBootstrap && window.__QLTPCHAY_BOOTSTRAP_SESSION) {
    payload = window.__QLTPCHAY_BOOTSTRAP_SESSION;
    window.__QLTPCHAY_BOOTSTRAP_SESSION = null;
  } else {
    payload = await apiRequest("/api/session/status", { sessionActivity });
  }
  updateAppInfo(payload);
  updateDebugConfig(payload);
  updatePaginationConfig(payload);
  updateAdminSessionState(payload);
}

function normalizeAdminTimeoutMinutes(value) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed <= 0) {
    return 360;
  }
  return Math.round(parsed);
}

function clearProtectedSessionData() {
  state.products = [];
  state.deletedProducts = [];
  state.productHistory = [];
  state.receiptHistory = [];
  state.transactions = [];
  state.summary = null;
  state.reports = null;
  state.adminLegacyAudit = null;
  state.adminLegacyAuditLoading = false;
  state.customers = [];
  state.suppliers = [];
  state.carts = [];
  state.purchases = [];
  state.activeCartId = null;
  state.activePurchaseId = null;
  state.inventoryReceiptDraft = {
    collapsed: true,
    productText: "",
    quantityDelta: "",
    batchCode: "",
    expiryDate: "",
    reason: "",
    note: "",
    items: [],
  };
  state.customerReturnDraft = {
    collapsed: true,
    sourceCartId: "",
    customerName: "",
    note: "",
    productText: "",
    quantity: "",
    unitRefund: "",
    batchCode: "",
    expiryDate: "",
    items: [],
  };
  state.bulkOrderSearchTerm = "";
  state.bulkOrderDraft = {
    customerText: "",
    entries: [],
    expandedEntryId: "",
    expandedRequestId: "",
    itemPickerOpen: false,
    itemPickerEntryId: "",
    itemPickerSearchTerm: "",
    lastSubmission: null,
    submitting: false,
  };
  state.supplierReturnDraft = {
    collapsed: true,
    sourcePurchaseId: "",
    supplierName: "",
    note: "",
    items: [],
  };
}

function getLoginReturnMenu() {
  return String(state.admin?.returnMenuAfterLogin || "inventory").trim() || "inventory";
}

function setLoginReturnMenu(menu) {
  state.admin = {
    ...(state.admin || {}),
    returnMenuAfterLogin: String(menu || "inventory").trim() || "inventory",
  };
}

function isLoginScreenTarget(target) {
  if (!target || target === document || target === window || target === document.documentElement || target === document.body) {
    return true;
  }
  return Boolean(
    globalBusyOverlay?.contains(target) ||
    globalBusyCard?.contains(target) ||
    adminLoginPanel?.contains(target) ||
    adminLoginForm?.contains(target)
  );
}

function redirectToLoginScreen({ rememberMenu = true, message = "" } = {}) {
  if (rememberMenu) {
    setLoginReturnMenu(state.activeMenu && state.activeMenu !== "login" ? state.activeMenu : "inventory");
  }
  clearProtectedSessionData();
  latestSyncUpdatedAt = {};
  if (appShell) {
    appShell.hidden = true;
  }
  if (state.activeMenu !== "login") {
    switchMenu("login");
  }
  renderAll();
  if (message) {
    showToast(message, true);
  }
}

function shouldBlockInteractionForLogin(event) {
  if (!state.admin?.enableLogin || state.admin?.authenticated) {
    return false;
  }
  if (isLoginScreenTarget(event.target)) {
    return false;
  }
  if (event.type === "keydown") {
    return ["Enter", " ", "Spacebar"].includes(event.key);
  }
  return true;
}

function handleBlockedLoginInteraction(event) {
  if (!shouldBlockInteractionForLogin(event)) {
    return false;
  }
  event.preventDefault();
  event.stopImmediatePropagation();
  const shouldGoLogin = window.confirm(
    [
      "Bạn cần đăng nhập để sử dụng hệ thống.",
      "Chọn OK để chuyển sang màn Login.",
      "Sau khi đăng nhập xong hệ thống sẽ quay lại màn trước đó.",
    ].join("\n"),
  );
  if (shouldGoLogin) {
    redirectToLoginScreen({ rememberMenu: true });
    adminUsernameInput?.focus();
  }
  return true;
}

async function performSessionLogout(message, options = {}) {
  try {
    const {
      returnMenuAfterLogin = "inventory",
      targetMenu = "login",
      nextLoginAccountType = "",
      focusPassword = false,
    } = options || {};
    const data = await apiRequest("/api/session/logout", {
      method: "POST",
      body: JSON.stringify({}),
    });
    updateAdminSessionState(data);
    if (nextLoginAccountType) {
      state.admin.loginAccountType = String(nextLoginAccountType || "").trim() || "admin";
      if (adminQuickUserSelect) {
        adminQuickUserSelect.value = state.admin.loginAccountType;
      }
      if (adminUsernameInput) {
        adminUsernameInput.value = "";
      }
    }
    if (state.admin?.enableLogin) {
      clearProtectedSessionData();
      state.admin.returnMenuAfterLogin = String(returnMenuAfterLogin || "inventory").trim() || "inventory";
      switchMenu(targetMenu || "login");
    }
    renderAll();
    if (focusPassword) {
      adminPasswordInput?.focus();
    }
    showToast(message || data.message);
  } catch (error) {
    showToast(error.message, true);
  }
}

function updateAdminSessionState(payload = {}) {
  const previous = state.admin || {};
  const authenticated = Boolean(payload.authenticated);
  const timeoutMinutes = normalizeAdminTimeoutMinutes(payload.timeout_minutes ?? payload.timeoutMinutes);
  const sessionStartedAt = String(payload.session_started_at ?? payload.sessionStartedAt ?? "").trim();
  const returnMenuAfterLogin = String(
    payload.return_menu_after_login ?? payload.returnMenuAfterLogin ?? previous.returnMenuAfterLogin ?? ""
  ).trim();
  const adminPath = String(payload.admin_path ?? payload.adminPath ?? "/admin").trim();
  state.admin = {
    authenticated,
    username: String(payload.username || ""),
    role: String(payload.role || ""),
    adminPath,
    permissions: Array.isArray(payload.permissions) ? payload.permissions.map((entry) => String(entry || "").trim()).filter(Boolean) : [],
    isAdmin: Boolean(payload.is_admin ?? payload.isAdmin),
    aiAssistantEnabled: Boolean(payload.ai_assistant_enabled ?? payload.aiAssistantEnabled),
    aiAllowUserOwnKey: Boolean(payload.ai_allow_user_own_key ?? payload.aiAllowUserOwnKey),
    aiUserCredentialStatus: String(payload.ai_user_credential_status ?? payload.aiUserCredentialStatus ?? "none"),
    enableLogin: Boolean(payload.enable_login ?? payload.enableLogin),
    enableAdminLockedEdit: Boolean(payload.enable_admin_locked_edit ?? payload.enableAdminLockedEdit),
    loginAccountType: previous.loginAccountType || "admin",
    sessionStartedAt,
    timeoutMinutes,
    returnMenuAfterLogin,
  };
  if (previous.authenticated && !authenticated && state.admin?.enableLogin) {
    redirectToLoginScreen({ rememberMenu: true });
  }
}

async function downloadAdminFile(path, fallbackName) {
  const response = await fetch(resolveAppUrl(path));
  if (!response.ok) {
    const data = await response.json();
    throw new Error(data.error || "Không tải được file.");
  }

  const blob = await response.blob();
  const contentDisposition = response.headers.get("Content-Disposition") || "";
  const matchedName = /filename="([^"]+)"/.exec(contentDisposition);
  const downloadName = matchedName?.[1] || fallbackName;
  const objectUrl = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = objectUrl;
  anchor.download = downloadName;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(objectUrl);
}

function readFileAsText(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(new Error("Không đọc được file."));
    reader.readAsText(file, "utf-8");
  });
}

function readFileAsBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || "");
      const base64 = result.includes(",") ? result.split(",", 2)[1] : result;
      resolve(base64);
    };
    reader.onerror = () => reject(new Error("Không đọc được file."));
    reader.readAsDataURL(file);
  });
}

async function refreshAdminLegacyAudit({ sessionActivity = "active", showErrorToast = false } = {}) {
  if (!state.admin?.isAdmin) {
    state.adminLegacyAudit = null;
    state.adminLegacyAuditLoading = false;
    renderAdminSection();
    return null;
  }
  state.adminLegacyAuditLoading = true;
  renderAdminSection();
  try {
    const payload = await apiRequest("/api/admin/legacy-audit", { sessionActivity });
    state.adminLegacyAudit = payload;
    renderAdminSection();
    return payload;
  } catch (error) {
    if (showErrorToast) {
      showToast(error.message, true);
    }
    throw error;
  } finally {
    state.adminLegacyAuditLoading = false;
    renderAdminSection();
  }
}

async function refreshReportData({ sessionActivity = "active" } = {}) {
  const focusMonth = state.reportFocusMonth || new Date().toISOString().slice(0, 7);
  const rangeMonths = Number(state.reportRangeMonths || 6);
  const params = new URLSearchParams({
    months: String(rangeMonths),
    focus_month: focusMonth,
  });
  if (hasCompleteReportDateFilter()) {
    params.set("start_date", state.reportStartDate);
    params.set("end_date", state.reportEndDate);
  }
  state.reports = await apiRequest(`/api/reports/monthly?${params.toString()}`, { sessionActivity });
  state.reportFocusMonth = state.reports?.focus_month || focusMonth;
  const shouldLoadReceiptHistory = state.activeMenu === "reports";
  if (shouldLoadReceiptHistory) {
    const receiptHistoryPayload = await apiRequest(
      `/api/receipts/history?${buildReceiptHistoryParams().toString()}`,
      { sessionActivity },
    );
    state.receiptHistory = receiptHistoryPayload.history || [];
    const npParams = new URLSearchParams();
    if (hasCompleteReportDateFilter()) {
      npParams.set("date_from", state.reportStartDate);
      npParams.set("date_to", state.reportEndDate);
    } else if (state.reportFocusMonth && /^\d{4}-\d{2}$/.test(state.reportFocusMonth)) {
      const [y, m] = state.reportFocusMonth.split("-").map(Number);
      const lastDay = new Date(y, m, 0).getDate();
      npParams.set("date_from", `${state.reportFocusMonth}-01`);
      npParams.set("date_to", `${state.reportFocusMonth}-${String(lastDay).padStart(2, "0")}`);
    }
    const [netProfitData, expensesData] = await Promise.all([
      apiRequest(`/api/reports/net-profit?${npParams.toString()}`, { sessionActivity }),
      apiRequest(`/api/expenses?${npParams.toString()}`, { sessionActivity }),
    ]);
    state.netProfitReport = netProfitData || null;
    state.expensesList = expensesData?.expenses || [];
  }
  return state.reports;
}

async function refreshProductAuxData({ sessionActivity = "active" } = {}) {
  const shouldLoadDeletedProducts = state.activeMenu === "history";
  const shouldLoadProductHistory = state.activeMenu === "products";
  const requests = [];

  if (shouldLoadDeletedProducts) {
    requests.push(
      apiRequest("/api/products/deleted", { sessionActivity }).then((payload) => {
        state.deletedProducts = payload.products || [];
      })
    );
  }

  if (shouldLoadProductHistory) {
    const historyParams = new URLSearchParams({ limit: "30" });
    if (state.productHistoryActorFilter.trim()) {
      historyParams.set("actor", state.productHistoryActorFilter.trim());
    }
    if (state.productHistoryStartDate) {
      historyParams.set("start_date", `${state.productHistoryStartDate}T00:00:00`);
    }
    if (state.productHistoryEndDate) {
      historyParams.set("end_date", `${state.productHistoryEndDate}T23:59:59`);
    }
    requests.push(
      apiRequest(`/api/products/history?${historyParams.toString()}`, { sessionActivity }).then((payload) => {
        state.productHistory = payload.history || [];
      })
    );
  }

  await Promise.all(requests);
  return {
    deletedProducts: state.deletedProducts,
    productHistory: state.productHistory,
  };
}

async function refreshData({ sessionAlreadyLoaded = false, sessionActivity = "active" } = {}) {
  isRefreshingState = true;
  try {
    if (!sessionAlreadyLoaded) {
      await refreshSessionStatus({ sessionActivity });
    }
    if (state.admin?.enableLogin && !state.admin?.authenticated) {
      redirectToLoginScreen({ rememberMenu: true });
      return { login_required: true };
    }

    const shouldLoadReports = state.activeMenu === "reports";
    const shouldLoadProductAuxData = ["products", "history"].includes(state.activeMenu);
    const [payload] = await Promise.all([
      apiRequest("/api/state?transaction_limit=16", { sessionActivity }),
      shouldLoadProductAuxData ? refreshProductAuxData({ sessionActivity }) : Promise.resolve(null),
      shouldLoadReports ? refreshReportData({ sessionActivity }) : Promise.resolve(null),
    ]);
    latestSyncUpdatedAt = payload.updated_at || {};
    updateAppInfo(payload);
    updatePaginationConfig(payload);
    updateDebugConfig(payload);
    updateProcurementStatus(payload.procurement || {});
    updateRuntimeVersion(payload);
    state.products = payload.products || [];
    state.summary = payload.summary || null;
    state.transactions = payload.transactions || [];
    state.customers = payload.customers || [];
    state.suppliers = payload.suppliers || [];
    state.carts = payload.carts || [];
    // #Issue181: So sánh snapshot đơn online sau mỗi lần tải state; snapshot cũ giúp phát hiện đơn mới kể cả khi tải lại trang.
    trackOnlineOrderUpdates(state.carts);
    state.purchases = payload.purchases || [];
    state.bulkOrderRequests = payload.bulk_order_requests || payload.bulkOrderRequests || [];
    state.documentCancelRequests = payload.document_cancel_requests || payload.documentCancelRequests || [];
    syncSalesState();
    if (state.admin?.isAdmin && state.activeMenu === "admin") {
      try {
        await refreshAdminLegacyAudit({ sessionActivity });
      } catch { }
    }
    renderAll();
    return payload;
  } finally {
    isRefreshingState = false;
  }
}

function openPurchaseDocumentById(purchaseId) {
  const purchase = state.purchases.find((entry) => entry.id === purchaseId) || null;
  if (!purchase) {
    throw new Error("Không tìm thấy phiếu nhập cần mở.");
  }
  state.activePurchaseId = purchase.id;
  state.purchasePanelCollapsed = false;
  state.purchaseDetailExpanded = true;
  state.selectedPurchaseItemsCollapsed = false;
  switchMenu("purchases");
  renderAll();
  focusPurchasePanel();
}

function openOrderDocumentById(cartId) {
  const cart = state.carts.find((entry) => entry.id === cartId) || null;
  if (!cart) {
    throw new Error("Không tìm thấy đơn hàng cần mở.");
  }
  state.showArchivedCarts = true;
  if (String(cart.paymentStatus || "").trim() === "paid") {
    state.showPaidOrders = true;
  }
  state.orderFilterCustomerId = "";
  state.orderSearchTerm = String(cart.orderCode || cart.customerName || cart.id || "").trim();
  state.pagination.orders = 1;
  state.expandedOrderId = cart.id;
  state.orderDetailItemsCollapsed = true;
  if (orderSearchInput) {
    orderSearchInput.value = state.orderSearchTerm;
  }
  switchMenu("orders");
  renderCartQueue();
  focusOrderDetailPanel();
}

function openOnlineOrderNotifications() {
  const notificationCount = (state.onlineOrderNotifications || []).length;
  state.showArchivedCarts = true;
  state.orderSearchTerm = "";
  state.pagination.orders = 1;
  const navigationResult = switchMenu("orders");
  if (navigationResult?.blocked) return;
  state.onlineOrderNotifications = [];
  writeStorage(STORAGE_KEYS.onlineOrderNotifications, []);
  renderAll();
  if (notificationCount) {
    showToast(`Đang mở danh sách đơn hàng; có ${notificationCount} đơn online cần xem.`);
  }
}

function openPurchaseConflictReview(productId, options = {}) {
  const product = getProductById(productId);
  state.purchaseConflictReview = {
    productId: Number(productId),
    productName: String(options.productName || product?.name || "").trim(),
    targetPurchaseId: String(options.targetPurchaseId || "").trim(),
    targetSupplierName: String(options.targetSupplierName || "").trim(),
  };
  const productName = String(options.productName || product?.name || "").trim();
  if (productName) {
    state.purchaseSearchTerm = productName;
    if (purchaseSearchInput) {
      purchaseSearchInput.value = productName;
    }
  }
  state.pagination.purchaseSuggestions = 1;
  state.pagination.purchaseOrders = 1;
  switchMenu("purchases");
  renderAll();
  focusPurchaseOrders();
}

function clearPurchaseConflictReview() {
  state.purchaseConflictReview = {
    productId: null,
    productName: "",
    targetPurchaseId: "",
    targetSupplierName: "",
  };
  renderPurchaseOrders();
}

function renderSummary(summary) {
  getInventoryUi().renderSummary(summary);
}

function renderProductOptions() {
  productOptions.innerHTML = state.products
    .map((product) => `<option value="${escapeHtml(product.name)}"></option>`)
    .join("");
}

function renderCustomerOptions() {
  customerOptions.innerHTML = getActiveCustomers()
    .map((customer) => `<option value="${escapeHtml(customer.name)}"></option>`)
    .join("");
}

function renderSupplierOptions() {
  const activePurchase = getActivePurchase();
  const prioritizedSupplierNames = activePurchase && !activePurchase.supplierName
    ? getSupplierSuggestionsForPurchase(activePurchase).map((entry) => normalizeText(entry.supplierName))
    : [];
  const priorityMap = new Map(prioritizedSupplierNames.map((name, index) => [name, index]));
  const activeSuppliers = getActiveSuppliers();
  const supplierNamesSet = new Set(activeSuppliers.map((s) => normalizeText(s.name)));
  const extraSupplierNames = [];
  (state.purchases || []).forEach((p) => {
    const sName = String(p.supplierName || "").trim();
    if (sName && !supplierNamesSet.has(normalizeText(sName))) {
      supplierNamesSet.add(normalizeText(sName));
      extraSupplierNames.push({ name: sName });
    }
  });
  const allSuppliers = [...activeSuppliers, ...extraSupplierNames];
  const sortSuppliers = (list) => {
    const originalIndexMap = new Map(list.map((supplier, index) => [supplier.id || supplier.name, index]));
    return list
      .slice()
      .sort((left, right) => {
        const leftPriority = priorityMap.get(normalizeText(left.name));
        const rightPriority = priorityMap.get(normalizeText(right.name));
        if (leftPriority !== undefined || rightPriority !== undefined) {
          return (leftPriority ?? Number.MAX_SAFE_INTEGER) - (rightPriority ?? Number.MAX_SAFE_INTEGER);
        }
        return (originalIndexMap.get(left.id || left.name) || 0) - (originalIndexMap.get(right.id || right.name) || 0);
      });
  };
  const sortedAllSuppliers = sortSuppliers(allSuppliers);
  const sortedActiveSuppliers = sortSuppliers(activeSuppliers);

  if (supplierOptions) {
    supplierOptions.innerHTML = sortedAllSuppliers
      .map((supplier) => `<option value="${escapeHtml(supplier.name)}">${escapeHtml(supplier.name)}</option>`)
      .join("");
  }

  // #Issue 183 + #Issue 172: Render dropdown chọn NCC từ danh bạ, giữ rule không khóa khi phiếu đã hoàn tất/hủy
  if (purchaseSupplierInput) {
    const supplierEditable = canEditPurchaseSupplier(activePurchase);
    const isSupplierInputLocked = Boolean(
      activePurchase &&
      (activePurchase.status === "ordered" || activePurchase._adminEditMode || isPurchaseStructureLockedByProcurementBatch(activePurchase))
    );
    const targetSupplierName = activePurchase?.supplierName || (supplierEditable ? state.pendingPurchaseSupplierName : "") || "";
    const exists = sortedActiveSuppliers.some((s) => normalizeText(s.name) === normalizeText(targetSupplierName));
    const extraOption = targetSupplierName && !exists
      ? `<option value="${escapeHtml(targetSupplierName)}">${escapeHtml(targetSupplierName)} (Hiện tại)</option>`
      : "";

    purchaseSupplierInput.innerHTML = `
      <option value="">-- Chọn nhà cung cấp --</option>
      <option value="__new__">+ Thêm nhà cung cấp mới...</option>
      ${extraOption}
      ${sortedActiveSuppliers.map((s) => `<option value="${escapeHtml(s.name)}">${escapeHtml(s.name)}${s.phone ? ` - ${escapeHtml(s.phone)}` : ""}</option>`).join("")}
    `;
    purchaseSupplierInput.value = targetSupplierName;
    purchaseSupplierInput.disabled = isSupplierInputLocked;
  }
}

function renderProducts() {
  getInventoryUi().renderProducts();
  syncPriceWarningGroups(productGrid);
}

function renderTransactions() {
  getInventoryUi().renderTransactions();
}

function renderProductMovementScreen() {
  getInventoryUi().renderProductMovementScreen();
}

function resetInventoryReceiptDraft({ keepCollapsed = false } = {}) {
  state.inventoryReceiptDraft = {
    collapsed: keepCollapsed ? state.inventoryReceiptDraft?.collapsed ?? true : true,
    adjustmentType: "inventory_adjustment",
    documentDate: "",
    productText: "",
    quantityDelta: "",
    batchCode: "",
    expiryDate: "",
    reason: "",
    note: "",
    items: [],
  };
}

function addInventoryReceiptDraftItem(productText, quantityDelta, batchCode = "", expiryDate = "") {
  const product = resolveProductFromText(productText);
  const delta = Number(quantityDelta);
  if (!Number.isFinite(delta) || delta === 0) {
    throw new Error("SL điều chỉnh phải khác 0.");
  }
  const roundedDelta = Number(delta.toFixed(2));
  const cleanBatchCode = String(batchCode || "").trim();
  const cleanExpiryDate = String(expiryDate || "").trim();
  const existing = state.inventoryReceiptDraft.items.find((item) => (
    Number(item.productId) === Number(product.id)
    && String(item.batchCode || "") === cleanBatchCode
    && String(item.expiryDate || "") === cleanExpiryDate
  ));
  if (existing) {
    existing.quantityDelta = Number((Number(existing.quantityDelta) + roundedDelta).toFixed(2));
    if (existing.quantityDelta === 0) {
      state.inventoryReceiptDraft.items = state.inventoryReceiptDraft.items.filter((item) => item.id !== existing.id);
    }
  } else {
    state.inventoryReceiptDraft.items.push({
      id: createId("inventory_receipt_item"),
      productId: product.id,
      productName: product.name,
      unit: product.unit,
      quantityDelta: roundedDelta,
      batchCode: cleanBatchCode,
      expiryDate: cleanExpiryDate,
    });
  }
  state.inventoryReceiptDraft.productText = "";
  state.inventoryReceiptDraft.quantityDelta = "";
  state.inventoryReceiptDraft.batchCode = "";
  state.inventoryReceiptDraft.expiryDate = "";
}

function renderInventoryReceiptSection() {
  if (!inventoryReceiptSection || !inventoryReceiptWrap || !inventoryReceiptToggleButton) {
    return;
  }
  const canAdjustInventory = canAdjustInventoryDirectly();
  inventoryReceiptSection.hidden = !canAdjustInventory;
  if (!canAdjustInventory) {
    return;
  }
  const draft = state.inventoryReceiptDraft;
  inventoryReceiptSection.classList.toggle("is-collapsed", draft.collapsed);
  inventoryReceiptWrap.hidden = draft.collapsed;
  inventoryReceiptToggleButton.textContent = draft.collapsed ? "Mở phiếu" : "Thu gọn";
  if (inventoryReceiptProductInput) inventoryReceiptProductInput.value = draft.productText || "";
  if (inventoryReceiptDeltaInput) inventoryReceiptDeltaInput.value = draft.quantityDelta || "";
  if (inventoryReceiptBatchCodeInput) inventoryReceiptBatchCodeInput.value = draft.batchCode || "";
  if (inventoryReceiptExpiryDateInput) inventoryReceiptExpiryDateInput.value = draft.expiryDate || "";
  if (inventoryReceiptTypeSelect) inventoryReceiptTypeSelect.value = draft.adjustmentType || "inventory_adjustment";
  if (inventoryReceiptDateInput) inventoryReceiptDateInput.value = draft.documentDate || "";
  if (inventoryReceiptReasonInput) inventoryReceiptReasonInput.value = draft.reason || "";
  if (inventoryReceiptNoteInput) inventoryReceiptNoteInput.value = draft.note || "";
  if (!inventoryReceiptItems) {
    return;
  }
  if (!draft.items.length) {
    inventoryReceiptItems.innerHTML = '<div class="empty-state">Chưa có dòng điều chỉnh. Hãy thêm sản phẩm cần tăng hoặc giảm tồn.</div>';
    return;
  }
  inventoryReceiptItems.innerHTML = draft.items.map((item) => `
    <article class="cart-item">
      <div class="cart-item-header">
        <div>
          <strong>${escapeHtml(item.productName)}</strong>
          <div class="cart-line-note">${Number(item.quantityDelta) > 0 ? "Tăng" : "Giảm"} ${escapeHtml(formatQuantity(Math.abs(item.quantityDelta)))} ${escapeHtml(item.unit)}</div>
          ${item.batchCode || item.expiryDate ? `<div class="cart-line-note">${item.batchCode ? `Lô ${escapeHtml(item.batchCode)}` : "Lô tự sinh"}${item.expiryDate ? ` • HSD ${escapeHtml(item.expiryDate)}` : ""}</div>` : ""}
        </div>
        <strong>${Number(item.quantityDelta) > 0 ? "+" : ""}${escapeHtml(formatQuantity(item.quantityDelta))}</strong>
      </div>
      <div class="line-actions">
        <button type="button" class="danger-button compact-button" data-inventory-receipt-action="remove" data-item-id="${item.id}">Bỏ dòng</button>
      </div>
    </article>
  `).join("");
}

function resetCustomerReturnDraft({ keepCollapsed = false } = {}) {
  state.customerReturnDraft = {
    collapsed: keepCollapsed ? state.customerReturnDraft?.collapsed ?? true : true,
    sourceCartId: "",
    customerName: "",
    note: "",
    productText: "",
    quantity: "",
    unitRefund: "",
    batchCode: "",
    expiryDate: "",
    items: [],
  };
}

function addCustomerReturnDraftItem(productText, quantity, unitRefund, batchCode = "", expiryDate = "") {
  const product = resolveProductFromText(productText);
  const parsedQuantity = Number(quantity);
  const parsedUnitRefund = Number(unitRefund);
  if (!Number.isFinite(parsedQuantity) || parsedQuantity <= 0) {
    throw new Error("Số lượng trả phải lớn hơn 0.");
  }
  if (!Number.isFinite(parsedUnitRefund) || parsedUnitRefund < 0) {
    throw new Error("Giá hoàn không hợp lệ.");
  }
  const roundedQuantity = Number(parsedQuantity.toFixed(2));
  const roundedUnitRefund = Number(parsedUnitRefund.toFixed(2));
  const cleanBatchCode = String(batchCode || "").trim();
  const cleanExpiryDate = String(expiryDate || "").trim();
  const existing = state.customerReturnDraft.items.find((item) => (
    Number(item.productId) === Number(product.id)
    && String(item.batchCode || "") === cleanBatchCode
    && String(item.expiryDate || "") === cleanExpiryDate
  ));
  if (existing) {
    existing.quantity = Number((Number(existing.quantity) + roundedQuantity).toFixed(2));
    existing.unitRefund = roundedUnitRefund;
  } else {
    state.customerReturnDraft.items.push({
      id: createId("customer_return_item"),
      productId: product.id,
      productName: product.name,
      unit: product.unit,
      quantity: roundedQuantity,
      unitRefund: roundedUnitRefund,
      batchCode: cleanBatchCode,
      expiryDate: cleanExpiryDate,
    });
  }
  state.customerReturnDraft.productText = "";
  state.customerReturnDraft.quantity = "";
  state.customerReturnDraft.unitRefund = "";
  state.customerReturnDraft.batchCode = "";
  state.customerReturnDraft.expiryDate = "";
}

function openCustomerReturnDraftFromCart(cartId) {
  const cart = getCartById(cartId);
  if (!cart || cart.status !== "completed") {
    throw new Error("Chỉ tạo phiếu trả hàng từ đơn đã chốt.");
  }
  state.customerReturnDraft = {
    collapsed: false,
    sourceCartId: cart.id,
    customerName: cart.customerName || "",
    note: cart.orderCode ? `Điều chỉnh sau đơn ${cart.orderCode}` : "",
    productText: "",
    quantity: "",
    unitRefund: "",
    batchCode: "",
    expiryDate: "",
    items: (cart.items || []).map((item) => ({
      id: createId("customer_return_item"),
      productId: item.productId,
      productName: item.productName,
      unit: item.unit,
      quantity: Number(item.quantity || 0),
      unitRefund: Number(item.unitPrice || 0),
      batchCode: "",
      expiryDate: "",
    })),
  };
}

function buildCustomerReturnEditorMarkup(cart) {
  const draft = state.customerReturnDraft;
  if (!cart || String(draft.sourceCartId || "") !== String(cart.id || "")) {
    return "";
  }
  const sourceCart = draft.sourceCartId ? getCartById(draft.sourceCartId) : null;
  const sourceLabel = sourceCart?.orderCode ? `Đơn nguồn: ${sourceCart.orderCode}` : "";
  return `
    <div class="document-detail-block" data-customer-return-editor="${escapeHtml(String(cart.id || ""))}">
      <article class="inline-alert warning">Trả hàng chỉ nên lập từ detail của đúng đơn đã xuất để tránh bấm nhầm và giữ đúng liên kết chứng từ.</article>
      ${sourceLabel ? `<article class="inline-alert">${escapeHtml(sourceLabel)}</article>` : ""}
      <label class="price-field">
        <span>Khách hàng</span>
        <input type="text" maxlength="120" value="${escapeHtml(draft.customerName || "")}" data-customer-return-customer-input placeholder="Tên khách hàng">
      </label>
      <label class="price-field">
        <span>Ghi chú</span>
        <input type="text" maxlength="160" value="${escapeHtml(draft.note || "")}" data-customer-return-note-input placeholder="Lý do trả hàng / ghi chú">
      </label>
      <div class="purchase-inline-grid">
        <label class="price-field">
          <span>Sản phẩm</span>
          <input type="text" list="productOptions" maxlength="120" value="${escapeHtml(draft.productText || "")}" data-customer-return-product-input placeholder="Gõ tên sản phẩm để thêm dòng">
        </label>
        <label class="price-field">
          <span>SL trả</span>
          <input type="number" min="0.01" step="0.01" value="${escapeHtml(draft.quantity || "")}" data-customer-return-quantity-input placeholder="0">
        </label>
        <label class="price-field">
          <span>Giá hoàn</span>
          <input type="number" min="0" step="1000" value="${escapeHtml(draft.unitRefund || "")}" data-customer-return-price-input placeholder="0">
        </label>
        <label class="price-field">
          <span>Mã lô</span>
          <input type="text" maxlength="80" value="${escapeHtml(draft.batchCode || "")}" data-customer-return-batch-code-input placeholder="Tùy chọn khi hàng trả về">
        </label>
        <label class="price-field">
          <span>Hạn dùng</span>
          <input type="date" value="${escapeHtml(draft.expiryDate || "")}" data-customer-return-expiry-date-input>
        </label>
      </div>
      <div class="customer-form-actions">
        <button type="button" class="ghost-button" data-customer-return-action="add">Thêm dòng</button>
      </div>
      <div class="cart-items-list">
        ${draft.items.length ? draft.items.map((item) => `
          <article class="cart-item">
            <div class="cart-item-header">
              <div>
                <strong>${escapeHtml(item.productName)}</strong>
                <div class="cart-line-note">${escapeHtml(item.unit)}</div>
                ${item.batchCode || item.expiryDate ? `<div class="cart-line-note">${item.batchCode ? `Lô ${escapeHtml(item.batchCode)}` : "Lô tự sinh"}${item.expiryDate ? ` • HSD ${escapeHtml(item.expiryDate)}` : ""}</div>` : ""}
              </div>
              <strong>${escapeHtml(formatCurrency(Number(item.quantity || 0) * Number(item.unitRefund || 0)))}</strong>
            </div>
            <div class="purchase-inline-grid">
              <label class="price-field"><span>SL trả</span><input type="number" min="0.01" step="0.01" value="${item.quantity}" data-customer-return-qty="${item.id}"></label>
              <label class="price-field"><span>Giá hoàn</span><input type="number" min="0" step="1000" value="${item.unitRefund}" data-customer-return-price="${item.id}"></label>
            </div>
            <div class="line-actions">
              <button type="button" class="danger-button compact-button" data-customer-return-action="remove" data-item-id="${item.id}">Bỏ dòng</button>
            </div>
          </article>
        `).join("") : '<div class="empty-state">Phiếu trả hàng khách đang trống. Giữ lại các dòng cần hoàn rồi bấm tạo phiếu.</div>'}
      </div>
      <div class="customer-form-actions">
        <button type="button" class="primary-button" data-customer-return-action="submit">Tạo phiếu trả khách</button>
        <button type="button" class="ghost-button" data-customer-return-action="close">Đóng phiếu trả</button>
      </div>
    </div>
  `;
}

function resetSupplierReturnDraft({ keepCollapsed = false } = {}) {
  state.supplierReturnDraft = {
    collapsed: keepCollapsed ? state.supplierReturnDraft?.collapsed ?? true : true,
    sourcePurchaseId: "",
    supplierName: "",
    note: "",
    productText: "",
    quantity: "",
    unitCost: "",
    items: [],
  };
}

function addSupplierReturnDraftItem(productText, quantity, unitCost) {
  const product = resolveProductFromText(productText);
  const parsedQuantity = Number(quantity);
  const parsedUnitCost = Number(unitCost);
  if (!Number.isFinite(parsedQuantity) || parsedQuantity <= 0) {
    throw new Error("Số lượng trả NCC phải lớn hơn 0.");
  }
  if (!Number.isFinite(parsedUnitCost) || parsedUnitCost < 0) {
    throw new Error("Giá trả NCC không hợp lệ.");
  }
  const roundedQuantity = Number(parsedQuantity.toFixed(2));
  const roundedUnitCost = Number(parsedUnitCost.toFixed(2));
  const existing = state.supplierReturnDraft.items.find((item) => (
    Number(item.productId) === Number(product.id)
    && !String(item.batchCode || "").trim()
  ));
  if (existing) {
    existing.quantity = Number((Number(existing.quantity) + roundedQuantity).toFixed(2));
    existing.unitCost = roundedUnitCost;
  } else {
    state.supplierReturnDraft.items.push({
      id: createId("supplier_return_item"),
      productId: product.id,
      productName: product.name,
      unit: product.unit,
      quantity: roundedQuantity,
      unitCost: roundedUnitCost,
      batchCode: "",
      expiryDate: "",
    });
  }
  state.supplierReturnDraft.productText = "";
  state.supplierReturnDraft.quantity = "";
  state.supplierReturnDraft.unitCost = "";
}

function openSupplierReturnDraftFromPurchase(purchaseId) {
  const purchase = state.purchases.find((entry) => entry.id === purchaseId) || null;
  if (!purchase || !["received", "paid"].includes(purchase.status)) {
    throw new Error("Chỉ tạo phiếu trả NCC từ phiếu đã nhập kho hoặc đã thanh toán.");
  }
  state.supplierReturnDraft = {
    collapsed: false,
    sourcePurchaseId: purchase.id,
    supplierName: purchase.supplierName || "",
    note: purchase.receiptCode ? `Điều chỉnh sau phiếu ${purchase.receiptCode}` : "",
    productText: "",
    quantity: "",
    unitCost: "",
    items: (purchase.items || []).map((item) => ({
      id: createId("supplier_return_item"),
      productId: item.productId,
      productName: item.productName,
      unit: item.unit,
      quantity: Number(item.quantity || 0),
      unitCost: Number(item.unitCost || 0),
      batchCode: String(item.batchCode || item.batch_code || ""),
      expiryDate: String(item.expiryDate || item.expiry_date || ""),
    })),
  };
}

function buildSupplierReturnEditorMarkup(purchase) {
  const draft = state.supplierReturnDraft;
  if (!purchase || String(draft.sourcePurchaseId || "") !== String(purchase.id || "")) {
    return "";
  }
  const sourcePurchase = draft.sourcePurchaseId ? state.purchases.find((entry) => entry.id === draft.sourcePurchaseId) : null;
  const sourceLabel = sourcePurchase?.receiptCode ? `Phiếu nguồn: ${sourcePurchase.receiptCode}` : "";
  return `
    <div class="document-detail-block" data-supplier-return-editor="${escapeHtml(String(purchase.id || ""))}">
      <article class="inline-alert warning">Trả NCC chỉ nên lập từ detail của đúng phiếu đã nhập để tránh nhầm với thao tác mở phiếu thông thường.</article>
      ${sourceLabel ? `<article class="inline-alert">${escapeHtml(sourceLabel)}</article>` : ""}
      <label class="price-field">
        <span>Nhà cung cấp</span>
        <input type="text" maxlength="120" value="${escapeHtml(draft.supplierName || "")}" data-supplier-return-supplier-input placeholder="Tên nhà cung cấp">
      </label>
      <label class="price-field">
        <span>Ghi chú</span>
        <input type="text" maxlength="160" value="${escapeHtml(draft.note || "")}" data-supplier-return-note-input placeholder="Lý do trả NCC / ghi chú">
      </label>
      <div class="purchase-inline-grid">
        <label class="price-field">
          <span>Sản phẩm</span>
          <input type="text" list="productOptions" maxlength="120" value="${escapeHtml(draft.productText || "")}" data-supplier-return-product-input placeholder="Gõ tên sản phẩm để thêm dòng">
        </label>
        <label class="price-field">
          <span>SL trả</span>
          <input type="number" min="0.01" step="0.01" value="${escapeHtml(draft.quantity || "")}" data-supplier-return-quantity-input placeholder="0">
        </label>
        <label class="price-field">
          <span>Giá trả NCC</span>
          <input type="number" min="0" step="1000" value="${escapeHtml(draft.unitCost || "")}" data-supplier-return-price-input placeholder="0">
        </label>
      </div>
      <div class="customer-form-actions">
        <button type="button" class="ghost-button" data-supplier-return-action="add">Thêm dòng</button>
      </div>
      <div class="cart-items-list">
        ${draft.items.length ? draft.items.map((item) => `
          <article class="cart-item">
            <div class="cart-item-header">
              <div>
                <strong>${escapeHtml(item.productName)}</strong>
                <div class="cart-line-note">${escapeHtml(item.unit)}</div>
                ${item.batchCode || item.expiryDate ? `<div class="cart-line-note">${item.batchCode ? `Lô ${escapeHtml(item.batchCode)}` : ""}${item.expiryDate ? `${item.batchCode ? " • " : ""}HSD ${escapeHtml(item.expiryDate)}` : ""}</div>` : ""}
              </div>
              <strong>${escapeHtml(formatCurrency(Number(item.quantity || 0) * Number(item.unitCost || 0)))}</strong>
            </div>
            <div class="purchase-inline-grid">
              <label class="price-field"><span>SL trả</span><input type="number" min="0.01" step="0.01" value="${item.quantity}" data-supplier-return-qty="${item.id}"></label>
              <label class="price-field"><span>Giá trả NCC</span><input type="number" min="0" step="1000" value="${item.unitCost}" data-supplier-return-price="${item.id}"></label>
            </div>
            <div class="line-actions">
              <button type="button" class="danger-button compact-button" data-supplier-return-action="remove" data-item-id="${item.id}">Bỏ dòng</button>
            </div>
          </article>
        `).join("") : '<div class="empty-state">Phiếu trả NCC đang trống. Giữ lại các dòng cần trả rồi bấm tạo phiếu.</div>'}
      </div>
      <div class="customer-form-actions">
        <button type="button" class="primary-button" data-supplier-return-action="submit">Tạo phiếu trả NCC</button>
        <button type="button" class="ghost-button" data-supplier-return-action="close">Đóng phiếu trả</button>
      </div>
    </div>
  `;
}

function renderActiveCartPanel() {
  getSalesUi().renderActiveCartPanel();
}

function renderSalesProductList() {
  getSalesUi().renderSalesProductList();
  syncPriceWarningGroups(salesProductList);
}

function renderCartItems() {
  getSalesUi().renderCartItems();
  syncPriceWarningGroups(cartItemsList);
}

function renderCartQueue() {
  getSalesUi().renderCartQueue();
}

function renderBulkOrdersScreen() {
  getBulkOrdersUi().renderBulkOrdersScreen();
  syncPriceWarningGroups(bulkOrderList);
}

function renderCustomers() {
  getEntitiesUi().renderCustomers();
}

function renderProductManageList() {
  getProductsUi().renderProductManageList();
  syncPriceWarningGroups(productManageList);
}

function renderPurchasePanel() {
  getPurchasesUi().renderPurchasePanel();
  syncPriceWarningGroups(purchasePanel);
}

function renderPurchaseSuggestions() {
  getPurchasesUi().renderPurchaseSuggestions();
}

function renderPurchaseOrders() {
  getPurchasesUi().renderPurchaseOrders();
}

function renderSuppliers() {
  getEntitiesUi().renderSuppliers();
}

function renderPaymentsScreen() {
  getPaymentsUi().renderPaymentsScreen();
}

function renderProductHistory() {
  getProductsUi().renderProductHistory();
}

function renderDeletedProducts() {
  if (!state.deletedProducts.length) {
    deletedProductList.innerHTML = '<div class="empty-state">Không có sản phẩm nào đã xóa.</div>';
    return;
  }

  const pageData = paginateItems(state.deletedProducts, "deletedProducts");
  deletedProductList.innerHTML = pageData.items
    .map(
      (product) => `
        <article class="product-row low-stock">
          <div class="product-row-head">
            <div>
              <div class="product-row-name"><span class="product-name-link" data-product-detail-trigger="${product.id}">${escapeHtml(product.name)}</span></div>
              <div class="product-row-meta">
                <span>${escapeHtml(product.category)}</span>
                <span>${escapeHtml(product.unit)}</span>
              </div>
            </div>
            <div class="product-row-stock">${escapeHtml(formatQuantity(product.current_stock))} ${escapeHtml(product.unit)}</div>
          </div>
          <div class="product-row-meta">
            <span>Đã xóa ${escapeHtml(formatDate(product.deleted_at))}</span>
            <span>Giá nhập ${escapeHtml(formatCurrency(product.price))}</span>
          </div>
          <div class="cart-line-note">Khi khôi phục, sản phẩm sẽ quay lại tồn kho, tạo đơn, nhập hàng và danh mục đang dùng.</div>
          <div class="row-actions">
            ${state.admin?.username === "masteradmin"
          ? `<button type="button" class="btn btn-outline compact-button" style="color: var(--danger);" data-deleted-product-action="hard-delete" data-product-id="${product.id}">Xóa hẳn</button>`
          : ""
        }
            <button type="button" class="ghost-button compact-button" data-deleted-product-action="restore" data-product-id="${product.id}">Khôi phục</button>
          </div>
        </article>
      `
    )
    .join("") + renderPagination("deletedProducts", pageData);
}

function renderDeletedCustomers() {
  getEntitiesUi().renderDeletedCustomers();
}

function renderDeletedSuppliers() {
  getEntitiesUi().renderDeletedSuppliers();
}

function renderReports() {
  getReportsAdminUi().renderReports();
}

function renderAdminSection() {
  getReportsAdminUi().renderAdminSection();
}

function renderAll() {
  if (appShell) {
    appShell.hidden = false;
  }
  showArchivedCarts.checked = state.showArchivedCarts;
  showCancelledOrders.checked = state.showCancelledOrders || false;
  showPaidOrders.checked = state.showPaidOrders;
  if (orderSourceFilter) {
    orderSourceFilter.value = state.orderSourceFilter || "all";
  }
  showCancelledPurchases.checked = state.showCancelledPurchases || false;
  showPaidPurchases.checked = state.showPaidPurchases || false;
  const activeCart = getActiveCart();
  const cartNoteEditable = canEditCartNote(activeCart);
  if (activeCart) {
    customerLookupInput.value = activeCart.customerName;
    if (salesNoteInput) {
      salesNoteInput.value = activeCart.note || "";
    }
  } else if (salesNoteInput) {
    salesNoteInput.value = "";
  }
  const activePurchase = getActivePurchase();
  const supplierEditable = canEditPurchaseSupplier(activePurchase);
  const noteEditable = canEditPurchaseNote(activePurchase);
  if (activePurchase) {
    purchaseSupplierInput.value = activePurchase.supplierName || (supplierEditable ? state.pendingPurchaseSupplierName : "") || "";
    purchaseNoteInput.value = activePurchase.note || "";
  } else {
    purchaseSupplierInput.value = state.pendingPurchaseSupplierName || "";
    purchaseNoteInput.value = "";
  }
  // #Issue 172: Không khóa ô nhập NCC và nút NCC khi phiếu đã hoàn tất (received/paid) hoặc đã hủy,
  // giúp người dùng có thể click chọn hoặc đổi NCC để tạo đơn nhập mới
  const isSupplierInputLocked = Boolean(activePurchase && (activePurchase.status === "ordered" || activePurchase._adminEditMode || isPurchaseStructureLockedByProcurementBatch(activePurchase)));
  if (purchaseSupplierInput) {
    purchaseSupplierInput.disabled = isSupplierInputLocked;
  }
  if (purchaseNoteInput) {
    purchaseNoteInput.disabled = Boolean(activePurchase) && !noteEditable;
  }
  if (salesNoteInput) {
    salesNoteInput.disabled = !activeCart || !cartNoteEditable;
  }
  if (purchaseSupplierMenuButton) {
    purchaseSupplierMenuButton.disabled = isSupplierInputLocked;
    purchaseSupplierMenuButton.title = activePurchase && (activePurchase.status === "ordered" || activePurchase._adminEditMode)
      ? "Chỉ phiếu nháp hoặc phiếu lỗi chưa nhập kho mới được đổi nhà cung cấp."
      : "";
  }
  if (productHistoryActorInput) {
    productHistoryActorInput.value = state.productHistoryActorFilter || "";
  }
  if (productHistoryStartDateInput) {
    productHistoryStartDateInput.value = state.productHistoryStartDate || "";
  }
  if (productHistoryEndDateInput) {
    productHistoryEndDateInput.value = state.productHistoryEndDate || "";
  }
  renderMenu();
  renderViewSections();
  renderScreenHeader();
  renderAppVersion();
  renderProcurementLockAlerts();
  renderInventoryDirectEditAccess();
  getInventoryUi().renderInventoryTabs();
  renderSummary(state.summary);
  renderProductOptions();
  renderCustomerOptions();
  renderSupplierOptions();
  renderInventoryReceiptSection();
  getInventoryUi().renderExpiringBatchesSection();
  getInventoryUi().renderStocktakeSection();
  renderProducts();
  renderProductManageList();
  renderProductHistory();
  renderProductSections();
  renderTransactions();
  renderProductMovementScreen();
  renderQuickSalePanel();
  renderActiveCartPanel();
  renderBulkOrdersScreen();
  renderSalesProductList();
  renderCartItems();
  renderCartQueue();
  renderCustomers();
  renderQuickPurchasePanel();
  renderPurchasePanel();
  renderPurchaseSuggestions();
  renderPurchaseOrders();
  renderProcurementPlanner();
  renderSuppliers();
  renderPaymentsScreen();
  renderDeletedProducts();
  renderDeletedCustomers();
  renderDeletedSuppliers();
  renderReports();
  renderAdminSection();
  renderAboutSection();
  renderAuditHistoryModal();
  renderCreateOrderEntryState();
  renderPurchaseEntryState();
  renderReportSections();
  renderEntityForms();
  maybeAutoOpenInventoryQuickPanel();
  renderScreenToolbox();
  renderFloatingSearchDock();
  refreshSearchClearButtons();
  scheduleStickyLayoutMetricsUpdate();
  settlePendingSavingUiReleases();
  window.__QLTPCHAY_APP_READY = true;
}

function setAuditHistoryOpen(nextValue) {
  state.auditHistory.open = Boolean(nextValue);
  if (!state.auditHistory.open) {
    state.auditHistory.loading = false;
  }
  renderAuditHistoryModal();
}

async function openCartAuditHistory(cartId) {
  const cart = getCartById(cartId);
  if (!cart) {
    throw new Error("Không tìm thấy đơn hàng để xem lịch sử.");
  }
  state.auditHistory = {
    open: true,
    title: `Lịch sử ${cart.orderCode || cart.customerName || "đơn hàng"}`,
    subtitle: `${cart.customerName || "Khách hàng"} • ${cart.status || "draft"}`,
    loading: true,
    entries: [],
  };
  renderAuditHistoryModal();
  try {
    const payload = await apiRequest(`/api/orders/${encodeURIComponent(cartId)}/history?limit=30`);
    const latestCart = payload.cart || cart;
    state.auditHistory = {
      open: true,
      title: `Lịch sử ${latestCart.orderCode || latestCart.customerName || "đơn hàng"}`,
      subtitle: `${latestCart.customerName || "Khách hàng"} • ${latestCart.status || "draft"}`,
      loading: false,
      entries: Array.isArray(payload.history) ? payload.history : [],
    };
  } catch (error) {
    state.auditHistory.loading = false;
    state.auditHistory.entries = [];
    renderAuditHistoryModal();
    throw error;
  }
  renderAuditHistoryModal();
}

async function openBulkOrderRequestAuditHistory(requestId) {
  const request = (state.bulkOrderRequests || []).find((entry) => String(entry?.request_id || "") === String(requestId || "")) || null;
  if (!request) {
    throw new Error("Không tìm thấy yêu cầu xuất nhanh để xem lịch sử.");
  }
  state.auditHistory = {
    open: true,
    title: `Lịch sử ${request.request_code || request.request_id || "yêu cầu xuất nhanh"}`,
    subtitle: `${request.requested_by || "Không rõ"} • ${request.status || "pending_approval"}`,
    loading: true,
    entries: [],
  };
  renderAuditHistoryModal();
  try {
    const payload = await apiRequest(`/api/orders/bulk-requests/${encodeURIComponent(requestId)}/history?limit=30`);
    const latestRequest = payload.request || request;
    state.auditHistory = {
      open: true,
      title: `Lịch sử ${latestRequest.request_code || latestRequest.request_id || "yêu cầu xuất nhanh"}`,
      subtitle: `${latestRequest.requested_by || "Không rõ"} • ${latestRequest.status || "pending_approval"}`,
      loading: false,
      entries: Array.isArray(payload.history) ? payload.history : [],
    };
  } catch (error) {
    state.auditHistory.loading = false;
    state.auditHistory.entries = [];
    renderAuditHistoryModal();
    throw error;
  }
  renderAuditHistoryModal();
}

// Issue 169: Helper mở modal chọn ngày cho các thao tác chuyển trạng thái (Xuất hàng / Nhập kho)
function promptDocumentActionDate({
  kicker = "Xác nhận chứng từ",
  title = "Chọn ngày",
  message = "",
  dateLabel = "Ngày thực hiện:",
  confirmText = "Xác nhận",
  defaultDate = "",
} = {}) {
  return new Promise((resolve) => {
    if (!documentActionDateModal) {
      resolve(null);
      return;
    }

    const today = new Date();
    const todayStr = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
    const initialDate = defaultDate || todayStr;

    if (documentActionDateKicker) documentActionDateKicker.textContent = kicker;
    if (documentActionDateTitle) documentActionDateTitle.textContent = title;
    if (documentActionDateMessage) {
      documentActionDateMessage.textContent = message;
      documentActionDateMessage.hidden = !message;
    }
    if (documentActionDateLabel) documentActionDateLabel.textContent = dateLabel;
    if (documentActionDateConfirmButton) documentActionDateConfirmButton.textContent = confirmText;
    if (documentActionDateInput) {
      documentActionDateInput.value = initialDate;
    }

    let settled = false;

    function cleanup() {
      documentActionDateModal.hidden = true;
      documentActionDateForm?.removeEventListener("submit", handleSubmit);
      documentActionDateCancelButton?.removeEventListener("click", handleCancel);
      documentActionDateCloseButton?.removeEventListener("click", handleCancel);
      documentActionDateModal?.removeEventListener("click", handleBackdropClick);
    }

    function handleSubmit(e) {
      e.preventDefault();
      if (settled) return;
      settled = true;
      const val = documentActionDateInput?.value || initialDate;
      cleanup();
      resolve(val);
    }

    function handleCancel() {
      if (settled) return;
      settled = true;
      cleanup();
      resolve(null);
    }

    function handleBackdropClick(e) {
      if (e.target.closest("[data-action-date-close='backdrop']")) {
        handleCancel();
      }
    }

    documentActionDateForm?.addEventListener("submit", handleSubmit);
    documentActionDateCancelButton?.addEventListener("click", handleCancel);
    documentActionDateCloseButton?.addEventListener("click", handleCancel);
    documentActionDateModal?.addEventListener("click", handleBackdropClick);

    documentActionDateModal.hidden = false;
    setTimeout(() => {
      documentActionDateInput?.focus();
    }, 50);
  });
}

function buildDocumentPrintMarkup({ title, metadata = [], rows = "", headers = [], subtotalAmount = 0, discountAmount = 0, totalAmount = 0 }) {
  const metadataMarkup = metadata
    .filter((entry) => String(entry?.value || "").trim())
    .map((entry) => `<p class="meta">${escapeHtml(entry.label)}: ${escapeHtml(entry.value)}</p>`)
    .join("");
  const headerMarkup = headers.map((label) => `<th>${escapeHtml(label)}</th>`).join("");
  return `
    <!doctype html>
    <html lang="vi">
    <head>
      <meta charset="utf-8">
      <title>${escapeHtml(title)}</title>
      <style>
        body { font-family: Arial, sans-serif; margin: 24px; color: #243127; }
        h1, p { margin: 0; }
        .meta { margin-top: 8px; color: #5a6a60; }
        table { width: 100%; border-collapse: collapse; margin-top: 24px; }
        th, td { border: 1px solid #cfd8cf; padding: 10px; text-align: left; vertical-align: top; }
        th { background: #eef4ef; }
        .subtext { display: block; margin-top: 4px; color: #5a6a60; font-size: 12px; }
        .total { margin-top: 18px; font-size: 18px; font-weight: 700; }
      </style>
    </head>
    <body>
      <h1>${escapeHtml(title)}</h1>
      ${metadataMarkup}
      <table>
        <thead>
          <tr>${headerMarkup}</tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
      <p class="meta">Tạm tính: ${escapeHtml(formatCurrency(subtotalAmount || 0))}</p>
      <p class="meta">Giảm giá khuyến mại: ${escapeHtml(formatCurrency(discountAmount || 0))}</p>
      <p class="total">Cần thanh toán: ${escapeHtml(formatCurrency(totalAmount || 0))}</p>
    </body>
    </html>
  `;
}

function getCartPrintStatusLabel(cart) {
  if (cart.paymentStatus === "paid") {
    return "Đã thanh toán";
  }
  if (cart.status === "completed") {
    return "Đã xuất hàng";
  }
  if (cart.status === "committed") {
    return "Chốt đơn";
  }
  return "Nháp";
}

function getPurchasePrintStatusLabel(purchase) {
  if (purchase.status === "paid") {
    return "Đã thanh toán";
  }
  if (purchase.status === "received") {
    return "Đã nhập kho";
  }
  if (purchase.status === "ordered") {
    return "Đã đặt";
  }
  return "Nháp";
}

// #Issue133: Helper format hiển thị số lượng theo đơn vị trong phiếu kèm số lượng cơ bản (nếu không phải đơn vị trọng lượng)
function isWeightUnit(unit) {
  const norm = normalizeLookup(unit);
  return ["kg", "lang", "gr", "gram", "can"].includes(norm);
}

function formatDocumentItemQuantityLabel(item) {
  const selectedUnit = (item.inputUnit ?? item.input_unit) || item.unit || "";
  const selectedQty = Number((item.inputQuantity ?? item.input_quantity) ?? item.quantity ?? 0);
  const baseQty = Number(item.quantity ?? 0);
  const baseUnit = item.unit || "";

  const selectedQtyStr = formatQuantity(selectedQty);
  if (!baseUnit || baseUnit.toLowerCase() === selectedUnit.toLowerCase() || isWeightUnit(selectedUnit)) {
    return `${selectedQtyStr} ${selectedUnit}`;
  }
  const baseQtyStr = formatQuantity(baseQty);
  return `${selectedQtyStr} ${selectedUnit} (${baseQtyStr} ${baseUnit})`;
}

function buildCartPrintMarkup(cart) {
  const rows = cart.items
    .map(
      (item, index) => {
        const itemDiscount = Number(item.discountAmount ?? item.discount_amount ?? 0);
        return `
        <tr>
          <td>${index + 1}</td>
          <td>${escapeHtml(item.productName)}</td>
          <td>${escapeHtml(formatDocumentItemQuantityLabel(item))}</td>
          <td>${formatCurrency(item.unitPrice)}</td>
          <td>
            ${formatCurrency(item.lineTotal)}
            ${itemDiscount > 0 ? `<span class="subtext">Giảm KM: -${formatCurrency(itemDiscount)}</span>` : ""}
          </td>
        </tr>
      `;
      }
    )
    .join("");
  return buildDocumentPrintMarkup({
    title: cart.orderCode || "Phiếu xuất hàng",
    metadata: [
      { label: "Khách hàng", value: cart.customerName || "Chưa có" },
      { label: "Địa chỉ giao", value: cart.shipAddress || "Chưa có" },
      { label: "Ghi chú", value: cart.note || "Chưa có" },
      { label: "Trạng thái", value: getCartPrintStatusLabel(cart) },
      { label: "Thời gian", value: formatDate(cart.paidAt || cart.completedAt || cart.committedAt || cart.updatedAt || cart.createdAt) || "Chưa có" },
    ],
    headers: ["STT", "Mặt hàng", "Số lượng", "Giá bán", "Thành tiền"],
    rows,
    subtotalAmount: cart.subtotalAmount || 0,
    discountAmount: cart.discountAmount || 0,
    totalAmount: cart.totalAmount || 0,
  });
}

function buildPurchasePrintMarkup(purchase) {
  const rows = purchase.items
    .map((item, index) => {
      const detailHints = [
        item.batchCode ? `Lô ${item.batchCode}` : "",
        item.expiryDate ? `HSD ${item.expiryDate}` : "",
      ].filter(Boolean);
      const itemDiscount = Number(item.discountAmount ?? item.discount_amount ?? 0);
      return `
        <tr>
          <td>${index + 1}</td>
          <td>
            ${escapeHtml(item.productName)}
            ${detailHints.length ? `<span class="subtext">${escapeHtml(detailHints.join(" • "))}</span>` : ""}
          </td>
          <td>${escapeHtml(formatDocumentItemQuantityLabel(item))}</td>
          <td>${formatCurrency(item.unitCost)}</td>
          <td>
            ${formatCurrency(item.lineTotal)}
            ${itemDiscount > 0 ? `<span class="subtext">Giảm KM: -${formatCurrency(itemDiscount)}</span>` : ""}
          </td>
        </tr>
      `;
    })
    .join("");
  return buildDocumentPrintMarkup({
    title: purchase.receiptCode || "Phiếu đặt hàng NCC",
    metadata: [
      { label: "Nhà cung cấp", value: purchase.supplierName || "Chưa có" },
      { label: "Trạng thái", value: getPurchasePrintStatusLabel(purchase) },
      { label: "Ghi chú", value: purchase.note || "" },
      { label: "Thời gian", value: formatDate(purchase.paidAt || purchase.receivedAt || purchase.updatedAt || purchase.createdAt) || "Chưa có" },
    ],
    headers: ["STT", "Mặt hàng", "Số lượng", "Giá nhập", "Thành tiền"],
    rows,
    subtotalAmount: purchase.subtotalAmount || 0,
    discountAmount: purchase.discountAmount || 0,
    totalAmount: purchase.totalAmount || 0,
  });
}

function openPrintPopup(markup, missingPopupMessage) {
  const popup = window.open("", "_blank", "width=960,height=720");
  if (!popup) {
    showToast(missingPopupMessage, true);
    return;
  }
  popup.document.open();
  popup.document.write(markup);
  popup.document.close();
  popup.focus();
  window.setTimeout(() => popup.print(), 250);
}

function printCart(cartId) {
  const cart = getCartById(cartId);
  if (!cart) {
    showToast("Không tìm thấy giỏ hàng để in.", true);
    return;
  }
  openPrintPopup(buildCartPrintMarkup(cart), "Trình duyệt đang chặn cửa sổ in phiếu xuất.");
}

function printPurchase(purchaseId) {
  const purchase = state.purchases.find((entry) => String(entry.id) === String(purchaseId));
  if (!purchase) {
    showToast("Không tìm thấy phiếu nhập để in.", true);
    return;
  }
  openPrintPopup(buildPurchasePrintMarkup(purchase), "Trình duyệt đang chặn cửa sổ in phiếu nhập.");
}

function formatTextNumber(val) {
  return new Intl.NumberFormat("vi-VN").format(Number(val || 0));
}

function copyCartText(cartId) {
  const cart = getCartById(cartId);
  if (!cart) {
    showToast("Không tìm thấy giỏ hàng để copy.", true);
    return;
  }
  const lines = [];
  cart.items.forEach((item, index) => {
    // #Issue133: Lấy đúng theo đơn vị trong phiếu và giá trị = SL (đơn vị) x giá 1 đơn vị
    // #Issue167: Hỗ trợ giảm giá theo từng sản phẩm
    const qtyDisplay = formatDocumentItemQuantityLabel(item);
    const selectedQty = Number((item.inputQuantity ?? item.input_quantity) ?? item.quantity ?? 0);
    const selectedQtyStr = formatQuantity(selectedQty);
    const unitPrice = Number(item.unitPrice || 0);
    const unitPriceStr = formatTextNumber(unitPrice);
    const totalStr = formatTextNumber(item.lineTotal);
    const itemDiscount = Number(item.discountAmount ?? item.discount_amount ?? 0);
    const discountPart = itemDiscount > 0 ? ` (-${formatTextNumber(itemDiscount)})` : "";
    lines.push(`${index + 1}. ${item.productName} ${qtyDisplay} : ${selectedQtyStr}x${unitPriceStr}${discountPart} = ${totalStr}`);
  });
  if (cart.discountAmount) {
    lines.push(`Khuyến mại: ${formatTextNumber(cart.discountAmount)}`);
  }
  if (cart.items.length > 0) {
    let totalsExpr = cart.items.map(item => formatTextNumber(item.lineTotal)).join('+');
    if (cart.discountAmount) {
      totalsExpr += ` - ${formatTextNumber(cart.discountAmount)}`;
    }
    lines.push(`Tổng cộng: ${totalsExpr} = ${formatTextNumber(cart.totalAmount)}`);
  } else {
    lines.push(`Tổng cộng: ${formatTextNumber(cart.totalAmount)}`);
  }
  const text = lines.join("\n");
  copyTextToClipboard(text, "Đã copy nội dung phiếu xuất dạng text.");
}

async function copyOrderZaloBill(cartId) {
  const data = await apiRequest(`/api/orders/${encodeURIComponent(cartId)}/zalo-bill`);
  const billText = String(data?.bill_text || "").trim();
  if (!billText) {
    showToast("Không có nội dung bill Zalo.", true);
    return;
  }
  await copyTextToClipboard(billText, "Đã copy mẫu Bill Zalo.");
}

function copyPurchaseText(purchaseId) {
  const purchase = state.purchases.find((entry) => String(entry.id) === String(purchaseId));
  if (!purchase) {
    showToast("Không tìm thấy phiếu nhập để copy.", true);
    return;
  }
  // #Issue133: Thêm câu hỏi lựa chọn có copy kèm giá nhập và thành tiền không
  const includePrice = window.confirm("Bạn có muốn copy kèm giá nhập và thành tiền không?");
  const lines = [];
  if (includePrice) {
    purchase.items.forEach((item, index) => {
      // #Issue167: Hỗ trợ giảm giá theo từng sản phẩm
      const qtyDisplay = formatDocumentItemQuantityLabel(item);
      const selectedQty = Number((item.inputQuantity ?? item.input_quantity) ?? item.quantity ?? 0);
      const selectedQtyStr = formatQuantity(selectedQty);
      const unitCost = Number(item.unitCost ?? item.unit_cost ?? 0);
      const unitCostStr = formatTextNumber(unitCost);
      const totalStr = formatTextNumber(item.lineTotal);
      const itemDiscount = Number(item.discountAmount ?? item.discount_amount ?? 0);
      const discountPart = itemDiscount > 0 ? ` (-${formatTextNumber(itemDiscount)})` : "";
      lines.push(`${index + 1}. ${item.productName} ${qtyDisplay} : ${selectedQtyStr}x${unitCostStr}${discountPart} = ${totalStr}`);
    });
    if (purchase.discountAmount) {
      lines.push(`Khuyến mại: ${formatTextNumber(purchase.discountAmount)}`);
    }
    if (purchase.items.length > 0) {
      let totalsExpr = purchase.items.map(item => formatTextNumber(item.lineTotal)).join('+');
      if (purchase.discountAmount) {
        totalsExpr += ` - ${formatTextNumber(purchase.discountAmount)}`;
      }
      lines.push(`Tổng cộng: ${totalsExpr} = ${formatTextNumber(purchase.totalAmount || 0)}`);
    } else {
      lines.push(`Tổng cộng: ${formatTextNumber(purchase.totalAmount || 0)}`);
    }
  } else {
    purchase.items.forEach((item, index) => {
      const qtyDisplay = formatDocumentItemQuantityLabel(item);
      lines.push(`${index + 1}. ${item.productName} ${qtyDisplay}`);
    });
  }
  const text = lines.join("\n");
  copyTextToClipboard(text, "Đã copy nội dung phiếu nhập dạng text.");
}

function copyTextToClipboard(text, successMessage) {
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(() => {
      showToast(successMessage);
    }).catch(err => {
      fallbackCopyTextToClipboard(text, successMessage);
    });
  } else {
    fallbackCopyTextToClipboard(text, successMessage);
  }
}

function fallbackCopyTextToClipboard(text, successMessage) {
  const textArea = document.createElement("textarea");
  textArea.value = text;
  textArea.style.top = "0";
  textArea.style.left = "0";
  textArea.style.position = "fixed";
  document.body.appendChild(textArea);
  textArea.focus();
  textArea.select();
  try {
    const successful = document.execCommand('copy');
    if (successful) {
      showToast(successMessage);
    } else {
      showToast("Không thể copy, trình duyệt từ chối.", true);
    }
  } catch (err) {
    showToast("Lỗi copy text.", true);
  }
  document.body.removeChild(textArea);
}

function prefillProduct(productId) {
  const product = getProductById(productId);
  if (!product) {
    return;
  }

  productLookupInput.value = product.name;
  productLookupInput.dispatchEvent(new Event("input", { bubbles: true }));
  productLookupInput.dispatchEvent(new Event("change", { bubbles: true }));
  switchMenu("inventory");
  openQuickPanel();
  quantityInput.focus();
}

async function submitTransaction(transactionType, productText, quantity, note = "", options = {}) {
  const product = resolveProductFromText(productText);
  const directAdjustment = Boolean(options.directAdjustment);
  const adjustmentReason = String(options.adjustmentReason || "").trim();
  const data = await apiRequest("/api/transactions", {
    method: "POST",
    body: JSON.stringify({
      product_id: Number(product.id),
      transaction_type: transactionType,
      quantity: Number(quantity),
      note,
      adjustment_reason: directAdjustment ? adjustmentReason : "",
    }),
  });

  quantityInput.value = "";
  noteInput.value = "";
  productLookupInput.value = product.name;
  productLookupInput.dispatchEvent(new Event("input", { bubbles: true }));
  productLookupInput.dispatchEvent(new Event("change", { bubbles: true }));
  await refreshData();
  showToast(data.message);
}

async function updateProductPrice(productId, price) {
  const data = await apiRequest(`/api/products/${productId}/price`, {
    method: "PUT",
    body: JSON.stringify({
      price: Number(price),
      actor: state.admin?.authenticated ? (state.admin.username || "Master Admin") : "Nhân viên",
    }),
  });
  state.editingPriceId = null;
  await refreshData();
  showToast(data.message);
}

async function updateProductSalePrice(productId, salePrice) {
  const data = await apiRequest(`/api/products/${productId}/sale-price`, {
    method: "PUT",
    body: JSON.stringify({
      sale_price: Number(salePrice),
      actor: state.admin?.authenticated ? (state.admin.username || "Master Admin") : "Nhân viên",
    }),
  });
  await refreshData();
  showToast(data.message);
}

async function submitInventoryReceiptDraft() {
  const draft = state.inventoryReceiptDraft;
  if (!draft.items.length) {
    throw new Error("Phiếu điều chỉnh đang trống.");
  }
  if (!String(draft.reason || "").trim()) {
    throw new Error("Lý do điều chỉnh là bắt buộc.");
  }
  const data = await apiRequest("/api/adjustments/inventory", {
    method: "POST",
    body: JSON.stringify({
      adjustment_type: draft.adjustmentType || "inventory_adjustment",
      document_date: String(draft.documentDate || "").trim(),
      reason: draft.reason.trim(),
      note: String(draft.note || "").trim(),
      items: draft.items.map((item) => ({
        product_id: item.productId,
        quantity_delta: item.quantityDelta,
        batch_code: item.batchCode || "",
        expiry_date: item.expiryDate || "",
      })),
    }),
  });
  resetInventoryReceiptDraft();
  await refreshData();
  showToast(`${data.message} ${data.receipt?.receipt_code || ""}`.trim());
}

async function submitCustomerReturnDraft() {
  const draft = state.customerReturnDraft;
  if (!draft.items.length) {
    throw new Error("Phiếu trả hàng khách đang trống.");
  }
  const customerName = String(draft.customerName || "").trim();
  if (!customerName) {
    throw new Error("Khách hàng là bắt buộc.");
  }
  const sourceCart = draft.sourceCartId ? getCartById(draft.sourceCartId) : null;
  const sourceReference = sourceCart?.orderCode ? `Đơn nguồn ${sourceCart.orderCode}` : "";
  const note = String(draft.note || "").trim();
  const finalNote = sourceReference && !note.includes(sourceReference)
    ? (note ? `${note} | ${sourceReference}` : sourceReference)
    : note;
  const data = await apiRequest("/api/returns/customers", {
    method: "POST",
    body: JSON.stringify({
      customer_name: customerName,
      note: finalNote,
      source_type: sourceCart?.orderCode ? "order" : "",
      source_code: sourceCart?.orderCode || "",
      items: draft.items.map((item) => ({
        product_id: item.productId,
        quantity: item.quantity,
        unit_refund: item.unitRefund,
        batch_code: item.batchCode || "",
        expiry_date: item.expiryDate || "",
      })),
    }),
  });
  resetCustomerReturnDraft();
  await refreshData();
  showToast(`${data.message} ${data.receipt?.receipt_code || ""}`.trim());
}

async function submitSupplierReturnDraft() {
  const draft = state.supplierReturnDraft;
  if (!draft.items.length) {
    throw new Error("Phiếu trả NCC đang trống.");
  }
  const supplierName = String(draft.supplierName || "").trim();
  if (!supplierName) {
    throw new Error("Nhà cung cấp là bắt buộc.");
  }
  const sourcePurchase = draft.sourcePurchaseId ? state.purchases.find((entry) => entry.id === draft.sourcePurchaseId) : null;
  const sourceReference = sourcePurchase?.receiptCode ? `Phiếu nguồn ${sourcePurchase.receiptCode}` : "";
  const note = String(draft.note || "").trim();
  const finalNote = sourceReference && !note.includes(sourceReference)
    ? (note ? `${note} | ${sourceReference}` : sourceReference)
    : note;
  const data = await apiRequest("/api/returns/suppliers", {
    method: "POST",
    body: JSON.stringify({
      supplier_name: supplierName,
      note: finalNote,
      source_type: sourcePurchase?.receiptCode ? "purchase" : "",
      source_code: sourcePurchase?.receiptCode || "",
      items: draft.items.map((item) => ({
        product_id: item.productId,
        quantity: item.quantity,
        unit_cost: item.unitCost,
        batch_code: item.batchCode || "",
      })),
    }),
  });
  resetSupplierReturnDraft();
  await refreshData();
  showToast(`${data.message} ${data.receipt?.receipt_code || ""}`.trim());
}

async function checkoutActiveCart() {
  const cart = getActiveCart();
  if (!cart) {
    throw new Error("Chưa có giỏ hàng nào đang mở.");
  }
  if (!cart.items.length) {
    throw new Error("Giỏ hàng đang trống.");
  }

  const shortagePlan = getCartShortagePlan(cart);
  if (shortagePlan.length) {
    if (isProcurementBatchMode()) {
      await routeShortageToProcurementPlanner(cart, "Batch mode đang bật. Hãy xử lý nhập thiếu cho đơn này trong màn Xử lý nhập thiếu.");
    }
    const shortageSummary = shortagePlan.map((entry) => `- ${formatShortagePlanLine(entry)}`).join("\n");
    const hasEnoughPendingPurchases = shortagePlan.every((entry) => entry.incomingQuantity >= entry.shortage);
    if (hasEnoughPendingPurchases) {
      const shouldOpenRelatedPurchase = window.confirm(`Đơn đang thiếu hàng nhưng đã có phiếu chờ nhập đủ số lượng:\n${shortageSummary}\n\nChọn OK để mở phiếu nhập chờ liên quan nếu cần chỉnh.\nChọn Cancel để quay lại đơn này.`);
      if (shouldOpenRelatedPurchase) {
        openRelatedPurchasesForShortagePlan(cart, shortagePlan);
        throw new Error("Đã mở phiếu nhập chờ liên quan để bạn kiểm tra hoặc chỉnh lại khi cần.");
      }
      throw new Error("Đơn đang thiếu hàng nhưng đã có phiếu nhập chờ đủ số lượng. Kiểm tra hàng về rồi chốt lại.");
    }

    if (canAdjustInventoryDirectly()) {
      const shouldAdjustStock = window.confirm(`Đơn đang thiếu hàng:\n${shortageSummary}\n\nChọn OK để sang màn tồn kho và tự điều chỉnh số lượng tồn theo quyền điều chỉnh tồn hiện tại.\nChọn Cancel nếu muốn xử lý tiếp qua phiếu nhập.`);
      if (shouldAdjustStock) {
        switchMenu("inventory");
        prefillProduct(shortagePlan[0].product?.id || shortagePlan[0].item.productId);
        throw new Error("Hãy điều chỉnh lại tồn kho rồi chốt đơn lại.");
      }
    }

    const shouldCreatePurchase = window.confirm(`Đơn đang thiếu hàng:\n${shortageSummary}\n\nApp sẽ tạo hoặc cập nhật phiếu nhập tương ứng cho phần còn thiếu.\nChọn OK để sang màn nhập hàng.\nChọn Cancel để quay lại đơn này.`);
    if (!shouldCreatePurchase) {
      throw new Error("Đã giữ nguyên đơn nháp. Hãy tạo hoặc chỉnh phiếu nhập khi cần.");
    }

    createPurchaseSuggestionFromCart(cart, shortagePlan);
    switchMenu("purchases");
    focusPurchasePanel();
    throw new Error("Đã tạo hoặc cập nhật phiếu nhập dự kiến để bù thiếu cho đơn này.");
  }

  const data = await apiRequest("/api/orders/checkout", {
    method: "POST",
    body: JSON.stringify({
      customer_name: cart.customerName,
      discount_amount: cart.discountAmount || 0,
      items: cart.items.map((item) => ({
        product_id: item.productId,
        quantity: item.quantity,
        unit_price: item.unitPrice,
      })),
    }),
  });

  const completedAt = data.order?.created_at || nowIso();
  const orderCode = data.order?.order_code || "";

  await refreshData();
  updateCart(cart.id, (currentCart) => ({
    ...currentCart,
    status: "completed",
    paymentStatus: "unpaid",
    completedAt,
    updatedAt: completedAt,
    orderCode,
  }));

  if (state.activeCartId === cart.id) {
    state.activeCartId = getDraftCarts().find((entry) => entry.id !== cart.id)?.id || null;
  }
  await persistCollectionsWithoutConflictCheck(["carts"]);
  await refreshData();
  printCart(cart.id);
  showToast(data.message);
}

function beginAdminEditCart(originalCartId, reason) {
  const cart = getCartById(originalCartId);
  if (!cart) return;
  cart._adminEditMode = true;
  cart._adminEditReason = reason;
  state.activeCartId = cart.id;
  state.activeCartPanelCollapsed = false;
  state.activeCartDetailExpanded = false;
  customerLookupInput.value = cart.customerName;
  switchMenu("create-order");
  saveAndRenderAll();
}

function beginAdminEditPurchase(originalPurchaseId, reason) {
  const purchase = state.purchases.find(p => String(p.id) === String(originalPurchaseId));
  if (!purchase) return;
  purchase._adminEditMode = true;
  purchase._adminEditReason = reason;
  state.activePurchaseId = purchase.id;
  state.purchasePanelCollapsed = false;
  state.purchaseDetailExpanded = false;
  purchaseSupplierInput.value = purchase.supplierName || "";
  purchaseNoteInput.value = purchase.note || "";
  switchMenu("purchases");
  saveAndRenderAll();
}


async function saveAdminBypassCart() {
  const cart = getActiveCart();
  if (!cart || !cart._adminEditMode) return;
  // #Issue37: Confirm the stock, movement-history, and audit impact before sending the locked-order edit.
  if (!window.confirm("Đơn này đã xuất hàng và đang bị khóa. Bạn đang dùng quyền Master Admin để sửa đơn. Thay đổi sẽ cập nhật lại tồn kho, lịch sử biến động và được ghi audit; đây không phải thao tác sửa thông thường. Bạn có chắc muốn tiếp tục không?")) return;
  const payload = {
    cart: {
      id: cart.id,
      customerId: cart.customerId,
      customerName: cart.customerName,
      items: (cart.items || []).map(item => ({
        id: item.id,
        productId: item.productId,
        productName: item.productName,
        quantity: item.quantity,
        unitPrice: item.unitPrice,
        inputQuantity: item.inputQuantity ?? item.input_quantity ?? item.quantity,
        inputUnit: item.inputUnit ?? item.input_unit ?? item.unit ?? "",
        conversionFactor: item.conversionFactor ?? item.conversion_factor ?? 1,
        discountAmount: item.discountAmount ?? item.discount_amount ?? 0,
        note: item.note || "",
      })),
      discountAmount: cart.discountAmount || 0,
      note: cart.note || "",
      shipAddress: cart.shipAddress || "",
    },
    adminEditReason: cart._adminEditReason,
  };
  const data = await apiRequest("/api/admin/orders/edit-locked", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  delete cart._adminEditMode;
  delete cart._adminEditReason;
  if (data.carts) {
    state.carts = data.carts;
    syncSalesState();
  }
  await refreshData();
  showToast(data.message || "Đã lưu thay đổi Admin.");
}

async function saveAdminBypassPurchase() {
  const purchase = getActivePurchase();
  if (!purchase || !purchase._adminEditMode) return;
  // #Issue37: Confirm the stock, movement-history, and audit impact before sending the locked-purchase edit.
  if (!window.confirm("Phiếu này đã nhập kho và đang bị khóa. Bạn đang dùng quyền Master Admin để sửa phiếu. Thay đổi sẽ cập nhật lại tồn kho, lịch sử biến động và được ghi audit; đây không phải thao tác sửa thông thường. Bạn có chắc muốn tiếp tục không?")) return;
  const payload = {
    purchase: {
      id: purchase.id,
      supplierId: purchase.supplierId,
      supplierName: purchase.supplierName,
      items: (purchase.items || []).map(item => ({
        id: item.id,
        productId: item.productId,
        productName: item.productName,
        quantity: item.quantity,
        unitCost: item.unitCost,
        inputQuantity: item.inputQuantity ?? item.input_quantity ?? item.quantity,
        inputUnit: item.inputUnit ?? item.input_unit ?? item.unit ?? "",
        conversionFactor: item.conversionFactor ?? item.conversion_factor ?? 1,
        discountAmount: item.discountAmount ?? item.discount_amount ?? 0,
        batchCode: item.batchCode || "",
        expiryInputMode: item.expiryInputMode || "direct",
        manufactureDate: item.manufactureDate || "",
        expiryDate: item.expiryDate || "",
        note: item.note || "",
      })),
      discountAmount: purchase.discountAmount || 0,
      note: purchase.note || "",
    },
    adminEditReason: purchase._adminEditReason,
  };
  const data = await apiRequest("/api/admin/purchases/edit-locked", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  delete purchase._adminEditMode;
  delete purchase._adminEditReason;
  if (data.purchases) {
    state.purchases = data.purchases;
  }
  await refreshData();
  showToast(data.message || "Đã lưu thay đổi Admin.");
}

async function commitActiveCart() {
  const cart = getActiveCart();
  if (!cart) {
    throw new Error("Chưa có đơn hàng nào đang mở.");
  }
  if (cart.status !== "draft") {
    throw new Error("Chỉ đơn nháp mới được chốt đơn.");
  }
  if (!cart.items.length) {
    throw new Error("Đơn hàng đang trống.");
  }

  const shortagePlan = getCartCommitPurchaseShortagePlan(cart);

  if (shortagePlan.length) {
    if (isProcurementBatchMode()) {
      await routeShortageToProcurementPlanner(cart, "Batch mode đang bật. Hãy xử lý nhập thiếu trước khi chốt đơn.");
    }
    const shortageSummary = shortagePlan.map((entry) => {
      const productName = entry.product?.name || entry.item.productName;
      const parts = [
        `${productName} cần ${formatQuantity(entry.item.quantity)}`,
        `khả dụng ${formatQuantity(entry.availableQuantity || 0)}`,
      ];
      if (entry.reservedByCommitted > 0) {
        parts.push(`đã giữ ${formatQuantity(entry.reservedByCommitted)}`);
      }
      if (entry.orderedIncomingQuantity > 0) {
        parts.push(`đã đặt chờ nhập ${formatQuantity(entry.orderedIncomingQuantity)}`);
      }
      if (entry.draftIncomingQuantity > 0) {
        parts.push(`nháp chờ đặt ${formatQuantity(entry.draftIncomingQuantity)}`);
      }
      return `- ${parts.join(", ")}`;
    }).join("\n");
    const hasEnoughDraftCoverage = shortagePlan.every((entry) => entry.draftIncomingQuantity >= entry.shortage);
    if (hasEnoughDraftCoverage) {
      const shouldOpenRelatedPurchase = window.confirm(`Đơn chưa đủ hàng khả dụng để chốt vì phần còn thiếu mới đang nằm ở phiếu nhập nháp/chờ đặt:\n${shortageSummary}\n\nChọn OK để mở phiếu nhập liên quan và chuyển tiếp sang Đã đặt khi phù hợp.\nChọn Cancel để quay lại đơn này.`);
      if (shouldOpenRelatedPurchase) {
        openRelatedPurchasesForShortagePlan(cart, shortagePlan);
        throw new Error("Đã mở phiếu nhập chờ liên quan để bạn kiểm tra hoặc chỉnh lại khi cần.");
      }
      throw new Error("Đơn chưa đủ hàng khả dụng để chốt. Hãy chuyển phiếu nhập liên quan sang Đã đặt hoặc bổ sung thêm số lượng.");
    }

    if (canAdjustInventoryDirectly()) {
      const shouldAdjustStock = window.confirm(`Đơn chưa đủ hàng khả dụng để chốt:\n${shortageSummary}\n\nChọn OK để sang màn tồn kho và tự điều chỉnh số lượng tồn theo quyền điều chỉnh tồn hiện tại.\nChọn Cancel nếu muốn xử lý tiếp qua phiếu nhập.`);
      if (shouldAdjustStock) {
        switchMenu("inventory");
        prefillProduct(shortagePlan[0].product?.id || shortagePlan[0].item.productId);
        throw new Error("Hãy điều chỉnh lại tồn kho rồi chốt đơn lại.");
      }
    }

    const shouldCreatePurchase = window.confirm(`Đơn chưa đủ hàng khả dụng để chốt:\n${shortageSummary}\n\nApp sẽ tạo hoặc cập nhật phiếu nhập tương ứng cho phần còn thiếu.\nChọn OK để sang màn nhập hàng.\nChọn Cancel để quay lại đơn này.`);
    if (!shouldCreatePurchase) {
      throw new Error("Đã giữ nguyên đơn nháp. Hãy tạo hoặc chỉnh phiếu nhập khi cần.");
    }

    createPurchaseSuggestionFromCart(cart, shortagePlan);
    switchMenu("purchases");
    focusPurchasePanel();
    throw new Error("Đã tạo hoặc cập nhật phiếu nhập dự kiến để bù thiếu cho đơn này.");
  }

  const data = await apiRequest("/api/orders/commit", {
    method: "POST",
    body: JSON.stringify({
      cart_id: cart.id,
    }),
  });

  await refreshData();
  state.activeCartId = cart.id;
  state.activeCartPanelCollapsed = mobileQuery.matches;
  state.activeCartDetailExpanded = false;
  showToast(data.message || "Đã chốt đơn.");
}

// Issue 169: Cho phép nhận ngày xuất khi chuyển sang đã xuất hàng
async function shipActiveCart({ shipDate = "" } = {}) {
  const cart = getActiveCart();
  if (!cart) {
    throw new Error("Chưa có đơn hàng nào đang mở.");
  }
  if (cart.status !== "committed") {
    throw new Error("Chỉ đơn đã chốt mới được xuất hàng.");
  }
  if (!cart.items.length) {
    throw new Error("Đơn hàng đang trống.");
  }

  const shortagePlan = getCartShortagePlan(cart);
  if (shortagePlan.length) {
    if (isProcurementBatchMode()) {
      await routeShortageToProcurementPlanner(cart, "Batch mode đang bật. Hãy xử lý nhập thiếu trước khi xuất hàng.");
    }
    const shortageSummary = shortagePlan.map((entry) => `- ${formatShortagePlanLine(entry)}`).join("\n");
    const hasEnoughPendingPurchases = shortagePlan.every((entry) => entry.incomingQuantity >= entry.shortage);
    if (hasEnoughPendingPurchases) {
      const shouldOpenRelatedPurchase = window.confirm(`Đơn đã chốt nhưng hiện chưa đủ hàng để xuất:\n${shortageSummary}\n\nChọn OK để mở phiếu nhập chờ liên quan nếu cần chỉnh.\nChọn Cancel để quay lại đơn này.`);
      if (shouldOpenRelatedPurchase) {
        openRelatedPurchasesForShortagePlan(cart, shortagePlan);
        throw new Error("Đã mở phiếu nhập chờ liên quan để bạn kiểm tra hoặc chỉnh lại khi cần.");
      }
      throw new Error("Đơn đã chốt nhưng hiện chưa đủ hàng để xuất. Kiểm tra hàng về rồi xuất lại.");
    }

    if (canAdjustInventoryDirectly()) {
      const shouldAdjustStock = window.confirm(`Đơn đã chốt nhưng hiện chưa đủ hàng để xuất:\n${shortageSummary}\n\nChọn OK để sang màn tồn kho và tự điều chỉnh số lượng tồn theo quyền điều chỉnh tồn hiện tại.\nChọn Cancel nếu muốn xử lý tiếp qua phiếu nhập.`);
      if (shouldAdjustStock) {
        switchMenu("inventory");
        prefillProduct(shortagePlan[0].product?.id || shortagePlan[0].item.productId);
        throw new Error("Hãy điều chỉnh lại tồn kho rồi xuất hàng lại.");
      }
    }

    const shouldCreatePurchase = window.confirm(`Đơn đã chốt nhưng hiện chưa đủ hàng để xuất:\n${shortageSummary}\n\nApp sẽ tạo hoặc cập nhật phiếu nhập tương ứng cho phần còn thiếu.\nChọn OK để sang màn nhập hàng.\nChọn Cancel để quay lại đơn này.`);
    if (!shouldCreatePurchase) {
      throw new Error("Đã giữ nguyên đơn đã chốt. Hãy tạo hoặc chỉnh phiếu nhập khi cần.");
    }

    createPurchaseSuggestionFromCart(cart, shortagePlan);
    switchMenu("purchases");
    focusPurchasePanel();
    throw new Error("Đã tạo hoặc cập nhật phiếu nhập dự kiến để bù thiếu cho đơn này.");
  }

  const data = await apiRequest("/api/orders/ship", {
    method: "POST",
    body: JSON.stringify({
      cart_id: cart.id,
      ship_date: shipDate || "",
    }),
  });

  await refreshData();
  if (state.activeCartId === cart.id) {
    state.activeCartId = getPendingCarts().find((entry) => entry.id !== cart.id)?.id || null;
  }
  state.activeCartDetailExpanded = false;
  showToast(data.message || "Đã xuất hàng.");
}

registerCoreControllerEvents({
  state,
  dom: {
    quickPanel,
    quickPanelToggle,
    menuPanel,
    menuToggleButton,
    floatingSearchDock,
    screenToolbox,
    floatingSearchToggle,
    floatingSearchInput,
    closeHelpButton,
    helpModal,
    closeAuditHistoryButton,
    auditHistoryModal,
    mobileQuery,
    scrollTopButton,
    scrollBottomButton,
    navBackButton,
    navForwardButton,
    openHelpButton,
    onlineOrderNoticeButton,
  },
  actions: {
    setQuickPanelCollapsed,
    setMenuCollapsed,
    scrollPageTo,
    navigateMenuHistory,
    setHelpOpen,
    setAuditHistoryOpen,
    revealEdgeHiddenClusterFromViewportClick,
    interceptEdgeHiddenClusterReveal,
    revealFloatingCluster,
    setFloatingSearchExpanded,
    syncFloatingSearchToSource,
    handleBlockedLoginInteraction,
    switchMenu,
    writeStorage,
    setFloatingClusterAutoHidden,
    updatePagination,
    updatePaginationPageSize,
    applyMobileCollapsedDefaults,
    resetFloatingClusterAutoHide,
    checkForRemoteUpdates,
    openOnlineOrderNotifications,
  },
  renderers: {
    renderMenu,
    renderAll,
    renderScreenToolbox,
  },
  queries: {
    getFloatingSearchSourceShell,
    getFloatingSearchSourceInput,
    hasFloatingSearchValue,
    isMobileFloatingClusterMode,
  },
  utils: {
    storageKeys: STORAGE_KEYS,
  },
});

registerProductsControllerEvents({
  state,
  dom: {
    productForm,
    productDetailEditor,
    productRecipeEditor,
    productImageUpload: document.getElementById("productImageUpload"),
    uploadProductImageButton: document.getElementById("uploadProductImageButton"),
    productFormCancelButton,
    productSyncBatchExpiryButton,
    productManageSearchInput,
    productHistoryActorInput,
    productHistoryStartDateInput,
    productHistoryEndDateInput,
    productManageList,
    productFormSection,
    productFormWrap,
    productFormToggleButton,
    productHistoryToggleButton,
    productUnitConversionsContainer,
    productAddUnitConversionButton,
    productDefaultPurchaseUnitSelect,
    productDefaultSaleUnitSelect,
    mobileQuery,
    btnProductFormChangeBaseUnit,
    changeBaseUnitModal,
    changeBaseUnitForm,
    changeBaseUnitProductId,
    changeBaseUnitProductName,
    changeBaseUnitOldUnit,
    changeBaseUnitCurrentStock,
    changeBaseUnitCurrentPrice,
    changeBaseUnitCurrentSalePrice,
    changeBaseUnitNewUnitInput,
    changeBaseUnitSuggestedList,
    changeBaseUnitRateOldToNew,
    changeBaseUnitRateNewToOld,
    changeBaseUnitKeepOldCheck,
    changeBaseUnitCancelButton,
    changeBaseUnitConfirmButton,
    changeBaseUnitCloseButton,
    previewNewStock,
    previewNewThreshold,
    previewNewPrice,
    previewNewSalePrice,
  },
  actions: {
    apiRequest,
    refreshData,
    refreshProductAuxData,
    switchMenu,
    prefillProduct,
    showToast,
    openProductFormSection,
    openProductHistorySection,
  },
  renderers: {
    renderProductSections,
    renderProductManageList,
    renderProductHistory,
  },
  queries: {
    getProductById,
    getProductDeleteImpact,
  },
  utils: {
    formatQuantity,
    syncPriceWarningGroup,
    syncPriceWarningGroups,
  },
});

registerInventoryControllerEvents({
  state,
  dom: {
    quickTransactionForm,
    quickClearAllStockButton,
    productLookupInput,
    productLookupUnitSelect,
    quantityInput,
    noteInput,
    productGrid,
    searchInput,
    orderSearchInput,
    purchaseSearchInput,
    transactionList,
    inventoryHistoryToggleButton,
    inventoryHistoryShortcutButton,
    productMovementForm,
    productMovementProductInput,
    productMovementFromDateInput,
    productMovementToDateInput,
    productMovementTypeSelect,
    productMovementSortSelect,
    productMovementKeywordInput,
    productMovementResetButton,
    productMovementList,
    productMovementCreateReceiptButton,
    inventoryReceiptToggleButton,
    inventoryReceiptProductInput,
    inventoryReceiptDeltaInput,
    inventoryReceiptBatchCodeInput,
    inventoryReceiptExpiryDateInput,
    inventoryReceiptAddButton,
    inventoryReceiptTypeSelect,
    inventoryReceiptDateInput,
    inventoryReceiptReasonInput,
    inventoryReceiptNoteInput,
    inventoryReceiptItems,
    inventoryReceiptClearButton,
    inventoryReceiptSubmitButton,
    inventoryTabBar,
    expiringBatchesDaysInput,
    expiringBatchesApplyButton,
    expiringBatchesToggleButton,
    stocktakeToggleButton,
    stocktakeProductInput,
    stocktakeActualQtyInput,
    stocktakeAddItemButton,
    stocktakeItemsList,
    stocktakeNoteInput,
    stocktakeSubmitButton,
  },
  actions: {
    apiRequest,
    refreshData,
    submitTransaction,
    startInventoryOutFlow,
    startInventoryInFlow,
    setActiveCart,
    setActivePurchase,
    switchMenu,
    showToast,
    updateProductPrice,
    prefillProduct,
    openProductMovementHistory,
    submitProductMovementFilters,
    resetProductMovementFilters,
    focusCreateOrderSelection,
    focusActiveCartPanel,
    focusPurchasePanel,
    focusInventoryHistorySection,
    setInventoryAdjustmentReason,
    openInventoryHistoryDocument,
    openInventoryReceiptDraft: (productId) => {
      state.inventoryReceiptDraft.collapsed = false;
      state.inventoryReceiptDraft.productText = getProductById(productId)?.name || "";
      state.inventoryReceiptDraft.quantityDelta = "";
      state.inventoryReceiptDraft.batchCode = "";
      state.inventoryReceiptDraft.expiryDate = "";
    },
    focusInventoryReceiptSection,
    addInventoryReceiptDraftItem,
    resetInventoryReceiptDraft,
    submitInventoryReceiptDraft,
  },
  renderers: {
    renderProducts,
    renderTransactions,
    renderProductMovementScreen,
    renderInventoryTabs: () => getInventoryUi().renderInventoryTabs(),
    renderExpiringBatchesSection: () => getInventoryUi().renderExpiringBatchesSection(),
    renderStocktakeSection: () => getInventoryUi().renderStocktakeSection(),
    renderCartQueue,
    renderPurchaseSuggestions,
    renderPurchaseOrders,
    renderInventoryReceiptSection,
  },
  queries: {
    getProductById,
    getInventoryAdjustmentReason,
    resolveProductFromText,
  },
  utils: {
    syncPriceWarningGroup,
    syncPriceWarningGroups,
    formatQuantity,
    normalizeLookup,
    escapeHtml,
  },
});

registerSalesControllerEvents({
  state,
  dom: {
    customerLookupInput,
    salesNoteInput,
    createNewCartButton,
    quickSalePanel,
    salesSearchInput,
    orderSearchInput,
    orderSourceFilter,
    showArchivedCarts,
    showCancelledOrders,
    showPaidOrders,
    salesProductList,
    cartItemsList,
    activeCartPanel,
    selectedCartToggleButton,
    orderDetailPanel,
    cartQueueList,
  },
  actions: {
    showToast,
    switchMenu,
    openCartForCustomer,
    openOrdersForCustomer,
    updateCart,
    toggleProductInActiveCart,
    updateCartItem,
    saveCartItem,
    removeCartItem,
    repeatCompletedCart,
    startCartMergePreview,
    clearCartMergePreview,
    applyPendingCartMerge,
    findDraftCartForCustomer,
    setActiveCart,
    createNewDraftForPendingMergeCustomer,
    clearPendingCartMergePrompt,
    saveAndRenderAll,
    persistCollections,
    flushPendingPersistCollections,
    refreshData,
    apiRequest,
    commitCart,
    commitActiveCart,
    shipCart,
    shipActiveCart,
    promptDocumentActionDate,
    checkoutCart,
    checkoutActiveCart,
    printCart,
    copyCartText,
    copyOrderZaloBill,
    openCartAuditHistory,
    updateProductSalePrice,
    createQuickSaleDocument,
    saveAdminBypassCart,
    resetQuickSaleDraft,
    cloneActiveCartIntoQuickSaleDraft,
    focusActiveCartPanel,
    focusOrderDetailPanel,
    focusOrderQueueItem,
    openCustomerReturnDraftFromCart,
    addCustomerReturnDraftItem,
    resetCustomerReturnDraft,
    submitCustomerReturnDraft,
    updateCartPaymentDetails,
    requestOrderCancellation,
    approveDocumentCancelRequest,
    rejectDocumentCancelRequest,
    setPaginationPageForItem,
    beginAdminEditCart,
    saveAdminBypassCart,
  },
  renderers: {
    renderQuickSalePanel,
    renderSalesProductList,
    renderCartItems,
    renderActiveCartPanel,
    renderCartQueue,
    renderCreateOrderEntryState,
  },
  queries: {
    getActiveCart,
    getCartById,
    canMergeCart,
    getPendingCartMergePreview,
    canEditCartNote,
    canEditCartDiscount,
    getCartCostWarning,
    getVisibleOrders,
    getLatestDocumentCancelRequest,
    getPendingDocumentCancelRequest,
    canApproveDocumentCancelRequests,
    getProductById,
  },
  utils: {
    formatCurrency,
    nowIso,
    syncPriceWarningGroup,
    escapeHtml,
    normalizeLookup,
  },
});

registerBulkOrdersControllerEvents({
  state,
  dom: {
    bulkCustomerLookupInput,
    bulkAddCustomerButton,
    bulkOrderSearchInput,
    bulkOrderRequestsPanel,
    bulkOrderResultSummary,
    bulkOrderList,
    bulkOrderSaveDraftButton,
    bulkOrderCommitValidButton,
    bulkItemPickerModal,
    bulkItemPickerCloseButton,
    bulkItemPickerSearchInput,
    bulkItemPickerList,
  },
  actions: {
    apiRequest,
    refreshData,
    showToast,
    routeBulkOrderShortagesFromResult,
    openBulkOrderRequestAuditHistory,
    createId,
    createRequestId,
    registerBulkOrderHelpers: (helpers = {}) => {
      if (typeof helpers.getCustomerDraftHint === "function") {
        bulkOrderUiHelpers.getCustomerDraftHint = helpers.getCustomerDraftHint;
      }
      if (typeof helpers.getCanCreateBulkDraft === "function") {
        bulkOrderUiHelpers.getCanCreateBulkDraft = helpers.getCanCreateBulkDraft;
      }
      if (typeof helpers.getCanCommitBulkOrders === "function") {
        bulkOrderUiHelpers.getCanCommitBulkOrders = helpers.getCanCommitBulkOrders;
      }
      if (typeof helpers.getCanManageBulkOrderRequests === "function") {
        bulkOrderUiHelpers.getCanManageBulkOrderRequests = helpers.getCanManageBulkOrderRequests;
      }
      if (typeof helpers.getRequiresBulkOrderApproval === "function") {
        bulkOrderUiHelpers.getRequiresBulkOrderApproval = helpers.getRequiresBulkOrderApproval;
      }
    },
  },
  renderers: {
    renderBulkOrdersScreen,
  },
  utils: {
    normalizeText,
  },
});

registerEntitiesControllerEvents({
  state,
  dom: {
    customerSearchInput,
    customerForm,
    customerFormCancelButton,
    customerFormToggleButton,
    customerLookupInput,
    openCartButton,
    customerNameInput,
    customerPhoneInput,
    customerAddressInput,
    customerZaloInput,
    customerAvatarInput,
    customerAvatarPreview,
    customerZaloIdInput,
    customerZaloGroupInput,
    customerDetailPanel,
    customerList,
    supplierSearchInput,
    supplierForm,
    supplierFormCancelButton,
    supplierFormToggleButton,
    supplierNameInput,
    supplierPhoneInput,
    supplierAddressInput,
    supplierNoteInput,
    supplierDetailPanel,
    supplierList,
    purchaseNoteInput,
    purchaseSupplierInput,
    deletedProductList,
    deletedCustomerList,
    deletedSupplierList,
  },
  actions: {
    openSupplierForm,
    openCartForCustomer,
    openOrdersForCustomer,
    upsertCustomer,
    upsertSupplier,
    clearPendingPurchaseSupplierFlow,
    createPurchaseDraftIfMissing,
    applySupplierToActiveDraft,
    updatePurchase,
    focusPurchasePanel,
    focusCustomerDetailPanel,
    focusSupplierDetailPanel,
    switchMenu,
    showToast,
    saveAndRenderAll,
    deleteCustomer,
    deleteSupplier,
    restoreCustomer,
    restoreSupplier,
    refreshData,
    apiRequest,
    setPaginationPageForItem,
  },
  renderers: {
    renderCustomers,
    renderSuppliers,
    renderEntityForms,
  },
  queries: {
    getCustomerDeleteImpact,
    getSupplierDeleteImpact,
    getVisibleCustomers,
    getVisibleSuppliers,
  },
  utils: {
    formatQuantity,
  },
});

registerPurchasesControllerEvents({
  state,
  dom: {
    createPurchaseDraftButton,
    togglePurchasePanelButton,
    quickPurchasePanel,
    purchaseSupplierInput,
    purchaseNoteInput,
    purchaseSupplierMenuButton,
    purchaseSearchInput,
    showCancelledPurchases,
    showPaidPurchases,
    purchaseSuggestionList,
    purchasePanel,
    purchaseOrderList,
    orderDetailPanel,
    mobileQuery,
  },
  actions: {
    createPurchaseDraftIfMissing,
    applySupplierToActiveDraft,
    deletePurchaseDraftLocally,
    saveAndRenderAll,
    focusPurchaseSuggestions,
    focusPurchasePanel,
    showToast,
    updatePurchase,
    apiRequest,
    persistCollections,
    persistCollectionsWithoutConflictCheck,
    flushPendingPersistCollections,
    updateProductPrice,
    refreshData,
    beginSupplierCreateFromPurchase,
    setSkipNextPurchaseSupplierChangePersist: (value) => { skipNextPurchaseSupplierChangePersist = value; },
    focusPurchaseOrders,
    switchMenu,
    addSuggestionToPurchase,
    repeatCompletedPurchase,
    startPurchaseMergePreview,
    clearPurchaseMergePreview,
    applyPendingPurchaseMerge,
    printPurchase,
    copyPurchaseText,
    openPurchaseConflictReview,
    clearPurchaseConflictReview,
    openPurchaseDocumentById,
    openSupplierReturnDraftFromPurchase,
    addSupplierReturnDraftItem,
    resetSupplierReturnDraft,
    submitSupplierReturnDraft,
    updatePurchasePaymentDetails,
    requestPurchaseCancellation,
    approveDocumentCancelRequest,
    rejectDocumentCancelRequest,
    createQuickPurchaseDocument,
    resetQuickPurchaseDraft,
    cloneActivePurchaseIntoQuickPurchaseDraft,
    setPaginationPageForItem,
    beginAdminEditPurchase,
    saveAdminBypassPurchase,
    promptDocumentActionDate,
  },
  renderers: {
    renderQuickPurchasePanel,
    renderPurchasePanel,
    renderPurchaseSuggestions,
    renderPurchaseOrders,
  },
  queries: {
    getActivePurchase,
    isDraftPurchase,
    getProductById,
    canEditPurchase,
    canEditPurchaseNote,
    canMergePurchase,
    getPendingPurchaseMergePreview,
    canEditPurchaseExpiryMetadata,
    canEditPurchaseDiscount,
    canEditPurchaseSupplier,
    hasPurchaseSupplier,
    canReceivePurchase,
    canCancelPurchase,
    canDeletePurchase,
    isUnsavedEmptyDraftPurchase,
    canMarkPurchasePaid,
    isRepairableInvalidPurchase,
    getOpenPurchaseSupplierConflictInsight,
    getLatestDocumentCancelRequest,
    getPendingDocumentCancelRequest,
    canApproveDocumentCancelRequests,
    getSkipNextPurchaseSupplierChangePersist: () => skipNextPurchaseSupplierChangePersist,
    getVisiblePurchases,
  },
  utils: {
    nowIso,
    mobileQuery,
    syncPriceWarningGroup,
    escapeHtml,
    normalizeLookup,
  },
});

registerPaymentsControllerEvents({
  state,
  dom: {
    paymentTabBar,
    paymentsSearchInput,
    paymentFilterSelect,
    paymentMethodFilter,
    paymentDateFrom,
    paymentDateTo,
    paymentResetFiltersButton,
    paymentDebtsToggleButton,
    paymentDebtsBody,
    paymentDetailPanel,
    paymentDocumentList,
  },
  actions: {
    showToast,
    openOrderDocumentById,
    openPurchaseDocumentById,
    updateCartPaymentDetails,
    updatePurchasePaymentDetails,
    loadPaymentDebtsReport,
  },
  renderers: {
    renderPaymentsScreen,
    renderAll,
  },
});

registerReportsAdminControllerEvents({
  state,
  dom: {
    reportMonthInput,
    reportRangeSelect,
    reportStartDateInput,
    reportEndDateInput,
    reportReceiptSearchInput,
    refreshReportsButton,
    clearReportDateFilterButton,
    reportFiltersToggleButton,
    expenseForm,
    expenseDateInput,
    expenseCategoryInput,
    expenseAmountInput,
    expenseNoteInput,
    reportExpenseList,
    adminLoginForm,
    adminUsernameInput,
    adminPasswordInput,
    adminQuickUserSelect,
    adminSessionHeader,
    adminSwitchUserSelect,
    adminLogoutButton,
    adminModulePanel,
    adminBackupButton,
    adminTestMailButton,
    adminTestMailStatus,
    adminRestoreButton,
    adminRestoreDbFile,
    adminLegacyAuditRefreshButton,
    adminLegacyApplySafeFixesButton,
  },
  actions: {
    refreshReportData,
    showToast,
    focusReportSection,
    apiRequest,
    updateAdminSessionState,
    performSessionLogout,
    downloadAdminFile,
    readFileAsText,
    readFileAsBase64,
    refreshData,
    refreshAdminLegacyAudit,
    switchMenu,
    openPurchaseDocumentById,
  },
  renderers: {
    renderReports,
    renderReportSections,
    renderAll,
  },
});

procurementRefreshButton?.addEventListener("click", async () => {
  try {
    await refreshProcurementPlanner();
    showToast("Đã làm mới màn xử lý nhập thiếu.");
  } catch (error) {
    showToast(error.message, true);
  }
});

procurementCreateSelectedButton?.addEventListener("click", async () => {
  let buildResult;
  try {
    buildResult = buildProcurementCreateLines();
  } catch (error) {
    showToast(error.message, !String(error.message || "").includes("Đang chuyển"));
    return;
  }
  const { lines, skipped } = buildResult;
  if (!lines.length) {
    showToast(skipped.length ? `Chưa tạo phiếu. ${skipped.join("; ")}` : "Chưa chọn mặt hàng hợp lệ để tạo phiếu.", true);
    return;
  }
  try {
    const payload = await apiRequest("/api/procurement/purchases/create-drafts", {
      method: "POST",
      body: JSON.stringify({
        lines,
        scope_type: state.procurementPlanner.scope?.type || "all",
        scope_code: state.procurementPlanner.scope?.code || "",
      }),
    });
    state.purchases = payload.purchases || state.purchases;
    const createdIds = Array.isArray(payload.created_purchase_ids) ? payload.created_purchase_ids : [];
    state.procurementPlanner.reviewPurchaseIds = createdIds.length ? createdIds : state.procurementPlanner.reviewPurchaseIds;
    state.procurementPlanner.reviewIndex = 0;
    state.procurementPlanner.extraRows = [];
    state.procurementPlanner.extraSearchTerm = "";
    (payload.created_purchases || []).forEach((purchase) => {
      (purchase.items || []).forEach((item) => {
        const key = String(item.productId || item.product_id || "");
        if (key) {
          delete state.procurementPlanner.selections[key];
        }
      });
    });
    if (payload.planner) {
      updateProcurementStatus({
        ...(payload.planner.status || {}),
        config: payload.planner.config || state.procurement.config,
        permissions: payload.planner.permissions || state.procurement.permissions,
      });
      state.procurementPlanner.rows = payload.planner.rows || [];
      state.procurementPlanner.scope = payload.planner.scope || state.procurementPlanner.scope;
    } else {
      await refreshProcurementPlanner();
    }
    syncSalesState();
    renderAll();
    const skipMessages = [...skipped, ...((payload.skipped || []).map((entry) => `${entry.product_name || entry.product_id}: ${entry.reason}`))];
    const suffix = skipMessages.length ? ` Bỏ qua: ${skipMessages.join("; ")}` : "";
    showToast(`${payload.message || "Đã tạo phiếu nhập từ planner."}${suffix}`);
  } catch (error) {
    showToast(error.message, true);
  }
});

procurementReviewButton?.addEventListener("click", () => {
  const reviewIds = getProcurementReviewPurchaseIds();
  if (!reviewIds.length) {
    showToast("Chưa có phiếu nhập batch để review.", true);
    return;
  }
  state.procurementPlanner.reviewOpen = true;
  state.procurementPlanner.reviewPurchaseIds = reviewIds;
  state.procurementPlanner.reviewIndex = 0;
  renderProcurementPlanner();
  procurementReviewPanel?.scrollIntoView({ behavior: "smooth", block: "start" });
  showToast("Đã chuyển sang màn xem trước các phiếu nhập batch vừa tạo.");
});

procurementStartBatchButton?.addEventListener("click", async () => {
  try {
    const payload = await apiRequest("/api/procurement/batch/start", {
      method: "POST",
      body: JSON.stringify({}),
    });
    resetProcurementPlannerBatchSessionState();
    updateProcurementStatus(payload);
    await refreshProcurementPlanner();
    showToast(payload.message || "Đã bắt đầu kỳ gom nhập.");
  } catch (error) {
    if (error?.payload?.code === "procurement_batch_start_conflicts") {
      state.procurementPlanner.startConflicts = Array.isArray(error.payload.conflicts) ? error.payload.conflicts : [];
      renderProcurementPlanner();
      procurementStatusPanel?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
    showToast(error.message, true);
  }
});

procurementFinishBatchButton?.addEventListener("click", async () => {
  if (!window.confirm("Kết thúc kỳ gom nhập và trả hệ thống về Daily mode?")) {
    return;
  }
  try {
    await finishActiveProcurementBatch({
      refreshPlanner: true,
      showToastMessage: true,
    });
  } catch (error) {
    showToast(error.message, true);
  }
});

procurementPlannerList?.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-procurement-action]");
  if (!target) return;
  if (target.dataset.procurementAction === "toggle-row") {
    const productId = target.dataset.productId;
    const selection = getProcurementSelection(productId);
    selection.selected = Boolean(target.checked);
    if (selection.selected) {
      const row = state.procurementPlanner.rows.find((entry) => String(entry.product_id) === String(productId)) || {};
      selection.quantity = selection.quantity || String(row.required_purchase || "");
      selection.unitCost = selection.unitCost || String(row.unit_cost || 0);
      selection.discountAmount = selection.discountAmount || "0";
    }
    renderProcurementPlannerPreservingScrollPosition();
  }
});

procurementPlannerList?.addEventListener("input", (event) => {
  const warningInput = event.target.closest("[data-price-warning-input]");
  if (warningInput) {
    syncPriceWarningGroup(warningInput.closest("[data-price-warning-group]"));
  }
  const input = event.target.closest("[data-procurement-field]");
  if (!input) return;
  const selection = getProcurementSelection(input.dataset.productId);
  const field = input.dataset.procurementField;
  if (field === "supplier") selection.supplierName = input.value;
  if (field === "quantity") selection.quantity = input.value;
  if (field === "unitCost") selection.unitCost = input.value;
  if (field === "discountAmount") selection.discountAmount = input.value;
});

procurementPlannerList?.addEventListener("change", (event) => {
  const mergeToggle = event.target.closest('[data-procurement-merge-action="toggle"]');
  if (mergeToggle) {
    toggleProcurementMergeSelection(mergeToggle.dataset.documentKey, Boolean(mergeToggle.checked));
    renderProcurementPlanner();
    return;
  }
  const input = event.target.closest("[data-procurement-field]");
  if (!input) return;
  const selection = getProcurementSelection(input.dataset.productId);
  const field = input.dataset.procurementField;
  if (field === "supplier") selection.supplierName = input.value;
  if (field === "quantity") selection.quantity = input.value;
  if (field === "unitCost") selection.unitCost = input.value;
  if (field === "discountAmount") selection.discountAmount = input.value;
  window.setTimeout(() => {
    renderProcurementPlannerPreservingScrollPosition();
  }, 0);
});

procurementPlannerList?.addEventListener("click", (event) => {
  const button = event.target.closest("[data-procurement-merge-action]");
  if (!button) {
    return;
  }
  const action = String(button.dataset.procurementMergeAction || "");
  if (action === "clear") {
    clearProcurementMergeSelection();
    renderProcurementPlanner();
    return;
  }
  if (action === "start") {
    try {
      startProcurementMergePreview();
    } catch (error) {
      showToast(error.message, true);
    }
  }
});

procurementExtraPanel?.addEventListener("click", (event) => {
  const button = event.target.closest("[data-procurement-extra-action]");
  if (!button) return;
  const action = String(button.dataset.procurementExtraAction || "");
  if (action === "toggle") {
    state.procurementPlanner.extraExpanded = !state.procurementPlanner.extraExpanded;
    renderProcurementPlannerPreservingScrollPosition();
    return;
  }
  if (action === "remove") {
    const productId = Number(button.dataset.productId || 0);
    removeProcurementExtraRowByProductId(productId);
    renderProcurementPlannerPreservingScrollPosition();
  }
});

procurementExtraPanel?.addEventListener("input", (event) => {
  const searchInput = event.target.closest('[data-procurement-extra-input="searchTerm"]');
  if (searchInput) {
    state.procurementPlanner.extraSearchTerm = searchInput.value;
    applyProcurementExtraSearchFilter();
    return;
  }
  const warningInput = event.target.closest("[data-price-warning-input]");
  if (warningInput) {
    syncPriceWarningGroup(warningInput.closest("[data-price-warning-group]"));
  }
  const input = event.target.closest("[data-procurement-extra-field]");
  if (!input) return;
  const productId = Number(input.dataset.productId || 0);
  const field = String(input.dataset.procurementExtraField || "");
  const targetRow = getProcurementExtraRowByProductId(productId);
  if (!targetRow || !field) return;
  targetRow[field] = input.value;
});

procurementExtraPanel?.addEventListener("change", (event) => {
  const selectInput = event.target.closest("[data-procurement-extra-select]");
  if (selectInput) {
    const productId = Number(selectInput.dataset.productId || 0);
    const product = state.products.find((entry) => Number(entry.id) === productId && !isDeletedEntity(entry));
    if (!product) {
      showToast("Không tìm thấy sản phẩm hợp lệ để thêm vào kỳ gom.", true);
      renderProcurementPlannerPreservingScrollPosition();
      return;
    }
    setProcurementExtraProductSelected(product, Boolean(selectInput.checked));
    renderProcurementPlannerPreservingScrollPosition();
    return;
  }
  const input = event.target.closest("[data-procurement-extra-field]");
  if (!input) return;
  const productId = Number(input.dataset.productId || 0);
  const field = String(input.dataset.procurementExtraField || "");
  const targetRow = getProcurementExtraRowByProductId(productId);
  if (!targetRow || !field) return;
  targetRow[field] = input.value;
  window.setTimeout(() => {
    renderProcurementPlannerPreservingScrollPosition();
  }, 0);
});

procurementReviewPanel?.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-procurement-review-action]");
  if (!button) return;
  const action = button.dataset.procurementReviewAction;
  const reviewIds = getProcurementReviewPurchaseIds();
  if (action === "back") {
    state.procurementPlanner.reviewOpen = false;
    try {
      await refreshProcurementPlanner();
      showToast("Đã quay lại màn batch và làm mới trạng thái.");
    } catch (error) {
      showToast(error.message, true);
    }
    return;
  }
  if (action === "save") {
    const purchaseId = button.dataset.purchaseId;
    const purchase = state.purchases.find((entry) => entry.id === purchaseId);
    if (!purchase) {
      showToast("Không tìm thấy phiếu nhập cần lưu.", true);
      return;
    }
    const card = button.closest('.procurement-review-card');
    if (!card) return;
    const supplierName = card.querySelector('[data-procurement-review-field="supplier"]')?.value?.trim() || "";
    const supplier = findActiveSupplierByName(supplierName);
    if (!supplier) {
      showToast("Nhà cung cấp của phiếu review chưa có trong danh bạ.", true);
      return;
    }
    const discountAmount = Number(card.querySelector('[data-procurement-review-field="discount"]')?.value || 0);
    const note = card.querySelector('[data-procurement-review-field="note"]')?.value || "";
    if (!Number.isFinite(discountAmount) || discountAmount < 0) {
      showToast("Giảm giá khuyến mại không hợp lệ.", true);
      return;
    }
    try {
      updatePurchase(purchase.id, (currentPurchase) => {
        const nextItems = (currentPurchase.items || []).map((item) => {
          const quantityInput = card.querySelector(`[data-procurement-item-field="quantity"][data-item-id="${CSS.escape(item.id)}"]`);
          const unitCostInput = card.querySelector(`[data-procurement-item-field="unitCost"][data-item-id="${CSS.escape(item.id)}"]`);
          const quantity = Number(quantityInput?.value || 0);
          const unitCost = Number(unitCostInput?.value || 0);
          if (!Number.isFinite(quantity) || quantity <= 0) {
            throw new Error(`Số lượng của ${item.productName} không hợp lệ.`);
          }
          if (!Number.isFinite(unitCost) || unitCost < 0) {
            throw new Error(`Giá nhập của ${item.productName} không hợp lệ.`);
          }
          return {
            ...item,
            quantity: Number(quantity.toFixed(2)),
            unitCost: Number(unitCost.toFixed(2)),
          };
        });
        const subtotal = nextItems.reduce((sum, item) => sum + Number(item.quantity || 0) * Number(item.unitCost || 0), 0);
        if (discountAmount > subtotal) {
          throw new Error("Giảm giá khuyến mại không được lớn hơn tạm tính của phiếu.");
        }
        return {
          supplierId: supplier.id || currentPurchase.supplierId || "",
          supplierName: supplier.name,
          note,
          discountAmount: Number(discountAmount.toFixed(2)),
          items: nextItems,
          updatedAt: nowIso(),
        };
      });
      await persistCollections(["purchases"]);
      await refreshData();
      state.procurementPlanner.reviewOpen = true;
      state.procurementPlanner.reviewPurchaseIds = reviewIds;
      showToast("Đã lưu chi tiết phiếu nhập batch.");
    } catch (error) {
      showToast(error.message, true);
    }
  }
});

procurementReviewPanel?.addEventListener("input", (event) => {
  const warningInput = event.target.closest("[data-price-warning-input]");
  if (!warningInput) return;
  syncPriceWarningGroup(warningInput.closest("[data-price-warning-group]"));
});

let applicationBootPromise = null;

async function bootApplication() {
  if (applicationBootPromise) {
    return applicationBootPromise;
  }
  applicationBootPromise = (async () => {
    window.__QLTPCHAY_APP_READY = false;
    setupSearchClearButtons();
    setupStickyLayoutMetricsObserver();
    loadSalesState();
    setHelpOpen(false);
    applyMobileCollapsedDefaults();
    setQuickPanelCollapsed(true);

    try {
      await refreshSessionStatus({ initialBootstrap: true });
      await loadZaloGroups();
      if (state.admin?.enableLogin && !state.admin?.authenticated) {
        state.activeMenu = "login";
        state.menuHistory = ["login"];
        state.menuHistoryIndex = 0;
        renderAll();
        startAutoRefreshLoop();
        startProcurementLockHeartbeatLoop();
        return;
      }
      const payload = await refreshData({ sessionAlreadyLoaded: true });
      const migrated = await migrateLegacyCollectionsIfNeeded(payload);
      if (!readStorage(STORAGE_KEYS.migratedSyncState, false) && hasAnySyncedData(payload)) {
        writeStorage(STORAGE_KEYS.migratedSyncState, true);
      }
      if (migrated) {
        await refreshData();
      }
      startAutoRefreshLoop();
      startProcurementLockHeartbeatLoop();
    } catch (error) {
      showToast(error.message, true);
    } finally {
      window.__QLTPCHAY_APP_READY = true;
    }
  })();
  return applicationBootPromise;
}

void bootApplication();

procurementStatusPanel?.addEventListener("click", (event) => {
  const button = event.target.closest("[data-procurement-conflict-action]");
  if (!button) return;
  const action = button.dataset.procurementConflictAction;
  if (action === "dismiss") {
    state.procurementPlanner.startConflicts = [];
    renderProcurementPlanner();
    return;
  }
  if (action === "open-purchase") {
    try {
      openPurchaseDocumentById(button.dataset.purchaseId);
      showToast("Đã mở phiếu nhập cần dọn conflict.");
    } catch (error) {
      showToast(error.message, true);
    }
  }
});

document.addEventListener("click", async (event) => {
  const menuBtn = event.target.closest('[data-menu="public-web-config"]');
  if (menuBtn) {
    try {
      const payload = await apiRequest("/api/admin/public-web-config");
      const config = payload.public_web || {};
      if (publicWebThumbMobile) publicWebThumbMobile.value = config.thumbnail_size_mobile || 120;
      if (publicWebThumbPc) publicWebThumbPc.value = config.thumbnail_size_pc || 240;
      if (publicWebBannerUrl) publicWebBannerUrl.value = config.banner_url || "";
      if (publicWebThemeColor) publicWebThemeColor.value = config.theme_color || "";
      const zaloConfig = payload.zalo_login || {};
      if (publicWebRequireZaloGroup) publicWebRequireZaloGroup.checked = !!zaloConfig.require_zalo_group_to_order;
    } catch (err) {
      // Ignored if not admin or not loaded yet
      if (err.message && !err.message.includes("Unauthorized")) {
        showToast("Không tải được cấu hình: " + err.message, true);
      }
    }
  }
});

if (publicWebConfigForm) {
  publicWebConfigForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = {
      thumbnail_size_mobile: parseInt(publicWebThumbMobile.value || "120", 10),
      thumbnail_size_pc: parseInt(publicWebThumbPc.value || "240", 10),
      banner_url: publicWebBannerUrl.value.trim(),
      theme_color: publicWebThemeColor.value.trim(),
      require_zalo_group_to_order: publicWebRequireZaloGroup ? publicWebRequireZaloGroup.checked : false,
    };
    try {
      await apiRequest("/api/admin/public-web-config", {
        method: "POST",
        body: JSON.stringify(data)
      });
      showToast("Đã lưu cấu hình Public Web.");
    } catch (err) {
      showToast("Lỗi lưu cấu hình: " + err.message, true);
    }
  });
}

document.addEventListener("click", (event) => {
  const trigger = event.target.closest("[data-product-detail-trigger]");
  if (trigger) {
    const productId = Number(trigger.dataset.productDetailTrigger);
    showProductDetailModal(productId);
  }
});

function showProductDetailModal(productId) {
  const product = state.products.find(p => p.id === productId) || state.deletedProducts.find(p => p.id === productId);
  if (!product) return;

  const modal = document.getElementById("productDetailModal");
  if (!modal) return;

  const title = document.getElementById("productDetailModalTitle");
  const modalNote = document.getElementById("productDetailModalNote");
  const imgContainer = document.getElementById("productDetailImagesContainer");
  const content = document.getElementById("productDetailContent");

  if (title) title.textContent = product.name;
  if (modalNote) {
    if (product.note && product.note.trim()) {
      modalNote.textContent = `📝 ${product.note.trim()}`;
      modalNote.hidden = false;
    } else {
      modalNote.textContent = "";
      modalNote.hidden = true;
    }
  }

  if (imgContainer) {
    imgContainer.innerHTML = "";
    if (product.images && product.images.length > 0) {
      product.images.forEach(url => {
        const img = document.createElement("img");
        img.src = url;
        img.alt = product.name;
        imgContainer.appendChild(img);
      });
      imgContainer.hidden = false;
    } else {
      imgContainer.hidden = true;
    }
  }

  if (content) {
    const rawDetails = (product.details || "").trim();
    const rawRecipe = (product.recipe || "").trim();
    if (rawDetails && rawDetails !== "<p><br></p>") {
      let detailsHtml = rawDetails;
      if (!detailsHtml.includes("<") && detailsHtml.includes("\n")) {
        detailsHtml = detailsHtml.replace(/\n/g, "<br>");
      }
      content.innerHTML = detailsHtml;
      content.hidden = false;
    } else if (!rawRecipe || rawRecipe === "<p><br></p>") {
      content.innerHTML = "<i>Chưa có thông tin chi tiết.</i>";
      content.hidden = false;
    } else {
      content.innerHTML = "";
      content.hidden = true;
    }
  }

  const recipeContainer = document.getElementById("productDetailRecipeContainer");
  const recipeEl = document.getElementById("productDetailRecipe");
  const rawRecipe = (product.recipe || "").trim();
  if (rawRecipe && rawRecipe !== "<p><br></p>") {
    let recipeHtml = rawRecipe;
    if (!recipeHtml.includes("<") && recipeHtml.includes("\n")) {
      recipeHtml = recipeHtml.replace(/\n/g, "<br>");
    }
    if (recipeEl) recipeEl.innerHTML = recipeHtml;
    if (recipeContainer) recipeContainer.hidden = false;
  } else {
    if (recipeEl) recipeEl.innerHTML = "";
    if (recipeContainer) recipeContainer.hidden = true;
  }

  const changeBaseUnitBtn = document.getElementById("productDetailChangeBaseUnitButton");
  if (changeBaseUnitBtn) {
    changeBaseUnitBtn.hidden = false;
    changeBaseUnitBtn.onclick = () => {
      modal.hidden = true;
      if (typeof window.openChangeBaseUnitModal === "function") {
        window.openChangeBaseUnitModal(product);
      }
    };
  }

  modal.hidden = false;
}

const initProductDetailModal = () => {
  const modal = document.getElementById("productDetailModal");
  if (!modal) return;
  const closeBtn = document.getElementById("closeProductDetailButton");
  if (closeBtn) {
    closeBtn.addEventListener("click", () => {
      modal.hidden = true;
    });
  }
  const backdrop = modal.querySelector(".help-backdrop");
  if (backdrop) {
    backdrop.addEventListener("click", () => {
      modal.hidden = true;
    });
  }
};
initProductDetailModal();


async function loadZaloGroups() {
  try {
    const payload = await apiRequest("/api/admin/zalo-groups");
    state.zaloGroups = payload.zalo_groups || [];
    renderZaloGroupsAdmin();
    renderZaloGroupsOptions();
  } catch (err) {
    console.error("Failed to load zalo groups", err);
  }
}

function renderZaloGroupsOptions() {
  const select = document.getElementById("customerZaloGroupInput");
  if (!select) return;
  const currentVal = select.value;
  select.innerHTML = '<option value="">-- Không thuộc nhóm nào --</option>' +
    state.zaloGroups.map(g => `<option value="${g.id}">${escapeHtml(g.name)}</option>`).join("");
  select.value = currentVal;
}

function renderZaloGroupsAdmin() {
  const tbody = document.getElementById("zaloGroupsTableBody");
  if (!tbody) return;
  tbody.innerHTML = state.zaloGroups.map(g => `
    <tr style="border-bottom: 1px solid var(--border-color);">
      <td style="padding: 8px;">${escapeHtml(g.name)}</td>
      <td style="padding: 8px;"><a href="${escapeHtml(g.zalo_url)}" target="_blank" style="color: var(--primary-color);">${escapeHtml(g.zalo_url)}</a></td>
      <td style="padding: 8px;">
        <button type="button" class="ghost-button compact-button" onclick="editZaloGroup('${g.id}')">Sửa</button>
        <button type="button" class="ghost-button compact-button" onclick="deleteZaloGroup('${g.id}')" style="color: var(--danger-color);">Xóa</button>
      </td>
    </tr>
  `).join("");
}

window.editZaloGroup = (id) => {
  const group = state.zaloGroups.find(g => g.id === id);
  if (!group) return;
  document.getElementById("zaloGroupIdInput").value = group.id;
  document.getElementById("zaloGroupNameInput").value = group.name;
  document.getElementById("zaloGroupUrlInput").value = group.zalo_url || "";
  document.getElementById("zaloGroupCancelBtn").style.display = "inline-block";
};

window.deleteZaloGroup = async (id) => {
  if (!confirm("Bạn có chắc chắn muốn xóa nhóm này?")) return;
  try {
    await apiRequest(`/api/admin/zalo-groups/${id}`, { method: "DELETE" });
    showToast("Đã xóa nhóm Zalo.");
    await loadZaloGroups();
  } catch (err) {
    showToast(err.message, true);
  }
};

const zgForm = document.getElementById("zaloGroupForm");
if (zgForm) {
  zgForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      id: document.getElementById("zaloGroupIdInput").value,
      name: document.getElementById("zaloGroupNameInput").value,
      zalo_url: document.getElementById("zaloGroupUrlInput").value
    };
    try {
      await apiRequest("/api/admin/zalo-groups", { method: "POST", body: JSON.stringify(payload) });
      showToast("Đã lưu nhóm Zalo.");
      zgForm.reset();
      document.getElementById("zaloGroupIdInput").value = "";
      document.getElementById("zaloGroupCancelBtn").style.display = "none";
      await loadZaloGroups();
    } catch (err) {
      showToast(err.message, true);
    }
  });
}
const zgCancel = document.getElementById("zaloGroupCancelBtn");
if (zgCancel) {
  zgCancel.addEventListener("click", () => {
    document.getElementById("zaloGroupForm").reset();
    document.getElementById("zaloGroupIdInput").value = "";
    zgCancel.style.display = "none";
  });
}

document.getElementById('publicHomeBtn')?.addEventListener('click', (e) => {
  e.preventDefault();
  let adminPath = (state.admin && state.admin.adminPath) || '/admin';
  if (adminPath.startsWith('/')) adminPath = adminPath.slice(1);
  if (adminPath.endsWith('/')) adminPath = adminPath.slice(0, -1);
  const path = window.location.pathname;
  let target = '/';
  const adminPathSegments = adminPath.split('/').filter(Boolean);
  const pathSegments = path.split('/').filter(Boolean);
  if (adminPathSegments.length > 0 && pathSegments.length >= adminPathSegments.length) {
    const tail = pathSegments.slice(-adminPathSegments.length);
    if (tail.join('/') === adminPathSegments.join('/')) {
      const head = pathSegments.slice(0, -adminPathSegments.length);
      target = '/' + head.join('/') + (head.length > 0 ? '/' : '');
    }
  }
  window.location.href = target;
});

// Pha 2: Manager Operations Portal controller
(() => {
  const rawInput = document.getElementById("operationsRawInput");
  const fileInput = document.getElementById("operationsFileInput");
  const noteInput = document.getElementById("operationsBatchNote");
  const previewBtn = document.getElementById("operationsPreviewBtn");
  const clearBtn = document.getElementById("operationsClearBtn");
  const stagingPanel = document.getElementById("operationsStagingPanel");
  const summaryEl = document.getElementById("operationsPreviewSummary");
  const warningsBox = document.getElementById("operationsWarningsBox");
  const tableBody = document.getElementById("operationsStagingTableBody");
  const commitBtn = document.getElementById("operationsCommitBtn");
  const historyRefreshBtn = document.getElementById("operationsHistoryRefreshBtn");
  const historyListEl = document.getElementById("operationsHistoryList");

  if (!rawInput || !previewBtn || !stagingPanel || !tableBody || !commitBtn || !historyListEl) {
    return;
  }

  let stagedPayload = null;

  function parseOperationsInput(rawText) {
    const trimmed = String(rawText || "").trim();
    if (!trimmed) {
      throw new Error("Vui lòng nhập nội dung hoặc chọn file trước khi thẩm định.");
    }
    if (trimmed.startsWith("[") || trimmed.startsWith("{")) {
      const parsed = JSON.parse(trimmed);
      const records = Array.isArray(parsed) ? parsed : (Array.isArray(parsed.records) ? parsed.records : []);
      if (!records.length) {
        throw new Error("JSON không chứa danh sách sản phẩm hợp lệ.");
      }
      return { format: "json", records };
    }
    const firstLine = trimmed.split(/\r?\n/)[0] || "";
    if (firstLine.includes(",") && !firstLine.includes("|") && !firstLine.includes("\t")) {
      return { format: "csv", content: trimmed };
    }
    const lines = trimmed
      .split(/\r?\n/)
      .map((line) => line.trim())
      .filter(Boolean);
    const records = lines.map((line) => {
      const parts = (line.includes("|") ? line.split("|") : line.split("\t")).map((p) => p.trim());
      return {
        name: parts[0] || "",
        unit: parts[1] || "gói",
        price: Number(String(parts[2] || "0").replace(/[^\d.-]/g, "")) || 0,
        sale_price: Number(String(parts[3] || "0").replace(/[^\d.-]/g, "")) || 0,
        category: parts[4] || "Đồ chay",
      };
    });
    return { format: "json", records };
  }

  function renderPreview(preview) {
    stagingPanel.hidden = false;
    summaryEl.innerHTML = [
      `<span class="badge">Tổng: ${Number(preview.total_input || 0)}</span>`,
      `<span class="badge">Món mới: ${Number(preview.new_count || 0)}</span>`,
      `<span class="badge">Cập nhật: ${Number(preview.update_count || 0)}</span>`,
      `<span class="badge">Cảnh báo: ${Number(preview.warning_count || 0)}</span>`,
    ].join("");

    const warnings = Array.isArray(preview.warnings) ? preview.warnings : [];
    if (warnings.length) {
      warningsBox.hidden = false;
      warningsBox.innerHTML = `<strong>Cảnh báo rủi ro (${warnings.length}):</strong><ul style="margin:6px 0 0 18px;">${warnings.map((w) => `<li>${escapeHtml(w)}</li>`).join("")}</ul>`;
    } else {
      warningsBox.hidden = true;
      warningsBox.innerHTML = "";
    }

    const items = Array.isArray(preview.items) ? preview.items : [];
    tableBody.innerHTML = items.map((item) => {
      const actionLabel = item.action === "new"
        ? "Mới"
        : (item.action === "skip" ? "Bỏ qua" : (item.action === "restore" ? "Khôi phục" : "Cập nhật"));
      const priceText = item.old_price != null && Number(item.old_price) !== Number(item.price)
        ? `${formatMoney(item.old_price)} → ${formatMoney(item.price)}`
        : formatMoney(item.price || 0);
      const saleText = item.old_sale_price != null && Number(item.old_sale_price) !== Number(item.sale_price)
        ? `${formatMoney(item.old_sale_price)} → ${formatMoney(item.sale_price)}`
        : formatMoney(item.sale_price || 0);
      const itemWarns = Array.isArray(item.warnings) && item.warnings.length
        ? item.warnings.map((w) => escapeHtml(w)).join("<br>")
        : "—";
      return `
        <tr style="border-bottom: 1px solid var(--border-color, #eee);">
          <td style="padding: 8px;">${Number(item.index || 0)}</td>
          <td style="padding: 8px;"><span class="badge">${escapeHtml(actionLabel)}</span></td>
          <td style="padding: 8px;">${escapeHtml(item.name || "")}</td>
          <td style="padding: 8px;">${escapeHtml(item.unit || "")}</td>
          <td style="padding: 8px;">${escapeHtml(priceText)}</td>
          <td style="padding: 8px;">${escapeHtml(saleText)}</td>
          <td style="padding: 8px; color: ${item.warnings?.length ? "#b42318" : "inherit"};">${itemWarns}</td>
        </tr>
      `;
    }).join("");
  }

  async function loadOperationsHistory() {
    if (!state.admin?.isAdmin) return;
    try {
      const data = await apiRequest("/api/admin/operations/history?limit=20", { sessionActivity: "passive" });
      const rows = Array.isArray(data.history) ? data.history : [];
      if (!rows.length) {
        historyListEl.innerHTML = '<p class="empty-note">Chưa có đợt vận hành nào được ghi nhận.</p>';
        return;
      }
      historyListEl.innerHTML = rows.map((row) => `
        <article class="list-card">
          <div class="list-card-header">
            <strong>${escapeHtml(row.batch_code)}</strong>
            <span class="badge">${escapeHtml(row.actor || "admin")}</span>
          </div>
          <p class="empty-note" style="margin: 4px 0;">
            Tổng: ${Number(row.total_items || 0)} | Tạo mới: ${Number(row.created_count || 0)} | Cập nhật: ${Number(row.updated_count || 0)} | Cảnh báo: ${Number(row.warnings_count || 0)}
          </p>
          ${row.note ? `<p style="margin: 4px 0;">Ghi chú: ${escapeHtml(row.note)}</p>` : ""}
          <p class="empty-note" style="margin: 4px 0 0;">${escapeHtml(String(row.created_at || "").replace("T", " ").slice(0, 19))}</p>
        </article>
      `).join("");
    } catch (err) {
      showToast(err.message, true);
    }
  }

  fileInput?.addEventListener("change", async () => {
    const file = fileInput.files?.[0];
    if (!file) return;
    try {
      rawInput.value = await readFileAsText(file);
      showToast(`Đã nạp file ${file.name}`);
    } catch (err) {
      showToast(err.message, true);
    }
  });

  clearBtn?.addEventListener("click", () => {
    rawInput.value = "";
    if (fileInput) fileInput.value = "";
    if (noteInput) noteInput.value = "";
    stagedPayload = null;
    stagingPanel.hidden = true;
    tableBody.innerHTML = "";
  });

  previewBtn.addEventListener("click", async () => {
    try {
      const parsed = parseOperationsInput(rawInput.value);
      const preview = await apiRequest("/api/admin/operations/preview", {
        method: "POST",
        body: JSON.stringify({ operation_type: "products", ...parsed }),
      });
      stagedPayload = parsed;
      renderPreview(preview);
      showToast("Đã phân tích và thẩm định dữ liệu.");
    } catch (err) {
      showToast(err.message, true);
    }
  });

  commitBtn.addEventListener("click", async () => {
    if (!stagedPayload) {
      showToast("Vui lòng chạy Phân tích & Thẩm định trước khi đẩy.", true);
      return;
    }
    if (!window.confirm("Xác nhận phê duyệt và đẩy đợt dữ liệu này lên hệ thống?")) {
      return;
    }
    try {
      const res = await apiRequest("/api/admin/operations/commit", {
        method: "POST",
        body: JSON.stringify({
          operation_type: "products",
          note: noteInput?.value || "",
          ...stagedPayload,
        }),
      });
      showToast(res.message || "Đã thực thi đợt vận hành.");
      stagedPayload = null;
      stagingPanel.hidden = true;
      await loadOperationsHistory();
      if (typeof syncStateFromServer === "function") {
        await syncStateFromServer({ silent: true });
      }
    } catch (err) {
      showToast(err.message, true);
    }
  });

  historyRefreshBtn?.addEventListener("click", () => {
    void loadOperationsHistory();
  });

  document.addEventListener("click", (event) => {
    if (event.target.closest('[data-menu="operations"]')) {
      void loadOperationsHistory();
    }
  });
})();

// #Issue201: Trợ lý AI Vận hành controller (Text + Ảnh, 2 bước Plan -> Confirm -> Execute, RBAC theo user)
(() => {
  const promptInput = document.getElementById("aiAssistantPromptInput");
  const imageInput = document.getElementById("aiAssistantImageInput");
  const imagesPreview = document.getElementById("aiAssistantImagesPreview");
  const planBtn = document.getElementById("aiAssistantPlanBtn");
  const clearBtn = document.getElementById("aiAssistantClearBtn");
  const resultPanel = document.getElementById("aiAssistantResultPanel");
  const replyBox = document.getElementById("aiAssistantReplyBox");
  const warningsBox = document.getElementById("aiAssistantWarningsBox");
  const actionsList = document.getElementById("aiAssistantActionsList");
  const confirmRow = document.getElementById("aiAssistantConfirmRow");
  const executeBtn = document.getElementById("aiAssistantExecuteBtn");
  const cancelBtn = document.getElementById("aiAssistantCancelBtn");
  const statusBadge = document.getElementById("aiAssistantPlanStatusBadge");
  const roleBadge = document.getElementById("aiAssistantRoleBadge");
  const historyList = document.getElementById("aiAssistantHistoryList");
  const historyRefreshBtn = document.getElementById("aiAssistantHistoryRefreshBtn");
  const legacyBatchWrap = document.getElementById("operationsLegacyBatchWrap");
  const keyModeSelect = document.getElementById("aiAssistantKeyModeSelect");
  const myCredCard = document.getElementById("aiMyCredentialCard");
  const myCredStatusBox = document.getElementById("aiMyCredentialStatusBox");
  const myCredForm = document.getElementById("aiMyCredentialForm");
  const myCredAccountInput = document.getElementById("aiMyCredAccountLabel");
  const myCredModelInput = document.getElementById("aiMyCredModel");
  const myCredModelPickerWrap = document.getElementById("aiMyCredModelPickerWrap");
  const myCredModelPicker = document.getElementById("aiMyCredModelPicker");
  const myCredModelStatus = document.getElementById("aiMyCredModelStatus");
  const myCredApiKeyInput = document.getElementById("aiMyCredApiKey");
  const myCredLoadModelsBtn = document.getElementById("aiMyCredLoadModelsBtn");
  const myCredDeleteBtn = document.getElementById("aiMyCredDeleteBtn");

  if (!promptInput || !planBtn || !resultPanel || !actionsList) {
    return;
  }

  let attachedImages = [];
  let currentPlanId = null;

  function renderMyCredentialStatus(allowOwn, cred) {
    if (myCredCard) {
      myCredCard.hidden = !Boolean(allowOwn);
    }
    if (keyModeSelect) {
      keyModeSelect.hidden = !Boolean(allowOwn);
    }
    if (myCredApiKeyInput) {
      myCredApiKeyInput.required = !Boolean(cred);
      myCredApiKeyInput.placeholder = cred
        ? "Để trống nếu chỉ đổi Model (nhập key mới sẽ cần Admin duyệt lại)"
        : "Key Google AI Studio (AIza...) hoặc Vertex AI Express (AQ....)";
    }
    if (!myCredStatusBox) return;
    if (!cred) {
      myCredStatusBox.textContent = "Chưa đăng ký tài khoản Gemini cá nhân. Bạn có thể gửi đăng ký bên dưới để Master Admin phê duyệt.";
      if (myCredDeleteBtn) myCredDeleteBtn.hidden = true;
      return;
    }
    const statusMap = {
      pending_approval: "Đang chờ Master Admin phê duyệt",
      approved: "Đã được Master Admin phê duyệt (sẵn sàng sử dụng)",
      rejected: "Bị Master Admin từ chối",
      revoked: "Đã bị Master Admin thu hồi",
    };
    const stText = statusMap[cred.status] || cred.status;
    myCredStatusBox.textContent = `Tài khoản: ${cred.account_label || "—"} (${cred.key_hint || "****"}) · Model: ${cred.model || "gemini-2.5-flash"} · Trạng thái: ${stText}${cred.review_note ? ` · Ghi chú Admin: ${cred.review_note}` : ""}`;
    if (myCredAccountInput && !myCredAccountInput.value) myCredAccountInput.value = cred.account_label || "";
    if (myCredModelInput) myCredModelInput.value = cred.model || "gemini-2.5-flash";
    if (myCredDeleteBtn) myCredDeleteBtn.hidden = false;
  }

  async function loadMyCredential() {
    if (!state.admin?.isAdmin && !state.admin?.aiAssistantEnabled) return;
    try {
      const data = await apiRequest("/api/ai/my-credential", { sessionActivity: "passive", showBusy: false });
      renderMyCredentialStatus(data.allow_user_own_gemini_key, data.credential);
    } catch (_err) {
      if (myCredCard) myCredCard.hidden = !Boolean(state.admin?.aiAllowUserOwnKey);
    }
  }

  function syncAiPanelRoleUi() {
    if (legacyBatchWrap) {
      legacyBatchWrap.hidden = !Boolean(state.admin?.isAdmin);
    }
    if (roleBadge) {
      roleBadge.textContent = state.admin?.isAdmin
        ? "Master Admin · Trợ lý AI"
        : (state.admin?.aiAssistantEnabled ? "Nhân viên · Trợ lý AI" : "Chưa bật Trợ lý AI");
    }
  }

  function renderAttachedImages() {
    if (!imagesPreview) return;
    imagesPreview.innerHTML = attachedImages.map((img, idx) => `
      <div style="position:relative;border:1px solid var(--line,#ddd);border-radius:8px;padding:4px;background:#fff;">
        <img src="data:${escapeHtml(img.mime_type)};base64,${img.data_base64}" alt="Ảnh ${idx + 1}" style="width:72px;height:72px;object-fit:cover;border-radius:6px;display:block;">
        <button type="button" class="danger-button compact-button" data-ai-remove-img="${idx}" style="margin-top:4px;width:100%;font-size:0.75rem;">Bỏ</button>
      </div>
    `).join("");
  }

  function renderAiPlanResult(data) {
    resultPanel.hidden = false;
    currentPlanId = data.plan_id || null;
    if (replyBox) {
      const srcTag = data.key_source === "user_own" ? "[Key Gemini cá nhân] " : "[Key hệ thống] ";
      replyBox.textContent = srcTag + (data.reply || "");
    }
    const warnings = Array.isArray(data.warnings) ? data.warnings : [];
    if (warningsBox) {
      if (warnings.length) {
        warningsBox.hidden = false;
        warningsBox.innerHTML = `<strong>Lưu ý &amp; Cảnh báo (${warnings.length}):</strong><ul style="margin:6px 0 0 18px;">${warnings.map((w) => `<li>${escapeHtml(w)}</li>`).join("")}</ul>`;
      } else {
        warningsBox.hidden = true;
        warningsBox.innerHTML = "";
      }
    }
    const actions = Array.isArray(data.actions) ? data.actions : [];
    if (actions.length) {
      actionsList.innerHTML = actions.map((act) => {
        const items = Array.isArray(act.payload?.items) ? act.payload.items : [];
        const itemsHtml = items.length
          ? `<ul style="margin:6px 0 0 18px;font-size:0.9rem;">${items.map((it) => {
              if (act.type === "create_inventory_adjustment") {
                return `<li>${escapeHtml(it.product_name || "")}: <strong>${it.quantity_delta > 0 ? "+" : ""}${escapeHtml(String(it.quantity_delta))}</strong> ${escapeHtml(it.unit || "")}</li>`;
              }
              const priceLabel = act.type === "create_quick_purchase"
                ? `${formatMoney(it.unit_cost ?? it.price ?? 0)}`
                : `${formatMoney(it.unit_price ?? it.price ?? 0)}`;
              return `<li>${escapeHtml(it.product_name || "")}: <strong>${escapeHtml(String(it.input_quantity ?? it.quantity))} ${escapeHtml(it.input_unit || it.unit || "")}</strong> × ${escapeHtml(priceLabel)}</li>`;
            }).join("")}</ul>`
          : "";
        const warnHtml = Array.isArray(act.warnings) && act.warnings.length
          ? `<p style="color:#b42318;margin:6px 0 0;font-size:0.88rem;">${act.warnings.map((w) => escapeHtml(w)).join(" • ")}</p>`
          : "";
        return `
          <article class="report-card">
            <div class="report-card-head">
              <strong>#${Number(act.index || 1)} · ${escapeHtml(act.label || act.type)}</strong>
              <span class="status-pill ${act.allowed ? "paid" : "cancelled"}">${act.allowed ? "Hợp lệ" : "Bị chặn"}</span>
            </div>
            <div class="report-card-row"><span>${escapeHtml(act.summary || "")}</span></div>
            ${itemsHtml}
            ${warnHtml}
          </article>
        `;
      }).join("");
    } else {
      actionsList.innerHTML = '<div class="empty-state">Yêu cầu chỉ tra cứu thông tin, không có thao tác ghi dữ liệu.</div>';
    }
    if (statusBadge) {
      statusBadge.textContent = actions.length ? (data.can_execute ? "Chờ xác nhận" : "Cần kiểm tra lại") : "Đã trả lời";
    }
    if (confirmRow) {
      confirmRow.hidden = !actions.length;
    }
    if (executeBtn) {
      executeBtn.disabled = !Boolean(data.can_execute);
    }
  }

  async function loadAiHistory() {
    syncAiPanelRoleUi();
    if (!state.admin?.isAdmin && !state.admin?.aiAssistantEnabled) {
      if (historyList) historyList.innerHTML = '<p class="empty-note">Trợ lý AI chưa được bật cho tài khoản này.</p>';
      return;
    }
    try {
      const data = await apiRequest("/api/ai/history?limit=20", { sessionActivity: "passive", showBusy: false });
      const rows = Array.isArray(data.history) ? data.history : [];
      if (!rows.length) {
        if (historyList) historyList.innerHTML = '<p class="empty-note">Chưa có lịch sử thao tác Trợ lý AI.</p>';
        return;
      }
      if (historyList) {
        historyList.innerHTML = rows.map((row) => `
          <article class="list-card">
            <div class="list-card-header">
              <strong>${escapeHtml(row.plan_id)}</strong>
              <span class="badge">${escapeHtml(row.username || "user")} · ${escapeHtml(row.status || "")} · ${row.key_source === "user_own" ? "Key cá nhân" : "Key hệ thống"}</span>
            </div>
            <p style="margin:4px 0;">${escapeHtml(row.prompt_text || "(Chỉ ảnh đính kèm)")}</p>
            ${row.summary ? `<p class="empty-note" style="margin:2px 0;">${escapeHtml(row.summary)}</p>` : ""}
            <p class="empty-note" style="margin:2px 0 0;">${Number(row.actions_count || 0)} hành động · ${Number(row.image_count || 0)} ảnh · ${escapeHtml(String(row.created_at || "").replace("T", " ").slice(0, 19))}</p>
          </article>
        `).join("");
      }
    } catch (err) {
      if (historyList) historyList.innerHTML = `<p class="empty-note">${escapeHtml(err.message)}</p>`;
    }
  }

  myCredForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const accountLabel = String(myCredAccountInput?.value || "").trim();
    const model = String(myCredModelInput?.value || "gemini-2.5-flash").trim();
    const apiKey = String(myCredApiKeyInput?.value || "").trim();
    try {
      const data = await apiRequest("/api/ai/my-credential", {
        method: "PUT",
        body: JSON.stringify({ account_label: accountLabel, model, api_key: apiKey }),
      });
      if (myCredApiKeyInput) myCredApiKeyInput.value = "";
      renderMyCredentialStatus(true, data.credential);
      showToast(data.message || "Đã gửi đăng ký tài khoản Gemini cá nhân chờ Admin duyệt.");
    } catch (err) {
      showToast(err.message, true);
    }
  });

  myCredModelPicker?.addEventListener("change", () => {
    const picked = String(myCredModelPicker.value || "").trim();
    if (picked && myCredModelInput) {
      myCredModelInput.value = picked;
    }
  });

  myCredLoadModelsBtn?.addEventListener("click", async () => {
    myCredLoadModelsBtn.disabled = true;
    const oldText = myCredLoadModelsBtn.textContent;
    myCredLoadModelsBtn.textContent = "Đang tải danh sách model...";
    if (myCredModelStatus) {
      myCredModelStatus.hidden = false;
      myCredModelStatus.textContent = "Đang kiểm tra API Key và tải danh sách model khả dụng...";
    }
    try {
      const apiKey = String(myCredApiKeyInput?.value || "").trim();
      const currentModel = String(myCredModelInput?.value || "").trim();
      const data = await apiRequest("/api/ai/my-credential/models", {
        method: "POST",
        body: JSON.stringify({ api_key: apiKey, model: currentModel }),
        showBusy: false,
      });
      const models = Array.isArray(data.models) ? data.models : [];
      const datalist = document.getElementById("aiGeminiModelSuggestions");
      if (datalist && models.length) {
        datalist.innerHTML = models
          .map((m) => `<option value="${escapeHtml(m.id)}">${escapeHtml(m.display_name || m.id)}</option>`)
          .join("");
      }
      if (myCredModelPicker && myCredModelPickerWrap) {
        if (models.length) {
          myCredModelPicker.innerHTML = [
            '<option value="">-- Chọn model khả dụng --</option>',
            ...models.map(
              (m) =>
                `<option value="${escapeHtml(m.id)}"${m.id === currentModel ? " selected" : ""}>${escapeHtml(m.id)}${m.display_name && m.display_name !== m.id ? ` (${escapeHtml(m.display_name)})` : ""}</option>`
            ),
          ].join("");
          myCredModelPickerWrap.hidden = false;
          if (myCredModelInput && !models.some((m) => m.id === currentModel)) {
            myCredModelInput.value = models[0].id;
            myCredModelPicker.value = models[0].id;
          }
        } else {
          myCredModelPickerWrap.hidden = true;
        }
      }
      const msg = data.message || `Tìm thấy ${models.length} model khả dụng.`;
      if (myCredModelStatus) {
        myCredModelStatus.hidden = false;
        myCredModelStatus.textContent = msg;
      }
      showToast(msg);
    } catch (err) {
      if (myCredModelStatus) {
        myCredModelStatus.hidden = false;
        myCredModelStatus.textContent = err.message;
      }
      showToast(err.message, true);
    } finally {
      myCredLoadModelsBtn.disabled = false;
      myCredLoadModelsBtn.textContent = oldText;
    }
  });

  myCredDeleteBtn?.addEventListener("click", async () => {
    if (!window.confirm("Gỡ bỏ tài khoản Gemini cá nhân đã liên kết?")) return;
    try {
      const data = await apiRequest("/api/ai/my-credential", { method: "DELETE" });
      if (myCredAccountInput) myCredAccountInput.value = "";
      if (myCredApiKeyInput) myCredApiKeyInput.value = "";
      renderMyCredentialStatus(true, null);
      showToast(data.message || "Đã gỡ kết nối tài khoản Gemini cá nhân.");
    } catch (err) {
      showToast(err.message, true);
    }
  });

  document.querySelectorAll("[data-ai-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      promptInput.value = btn.dataset.aiSample || "";
      promptInput.focus();
    });
  });

  imageInput?.addEventListener("change", async () => {
    const files = Array.from(imageInput.files || []).slice(0, 3);
    attachedImages = [];
    for (const file of files) {
      if (file.size > 5 * 1024 * 1024) {
        showToast(`Ảnh ${file.name} vượt quá 5MB.`, true);
        continue;
      }
      const dataUrl = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(new Error("Không đọc được file ảnh."));
        reader.readAsDataURL(file);
      });
      const idx = dataUrl.indexOf(",");
      if (idx > 0) {
        attachedImages.push({
          mime_type: file.type || "image/jpeg",
          data_base64: dataUrl.slice(idx + 1),
        });
      }
    }
    renderAttachedImages();
  });

  imagesPreview?.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-ai-remove-img]");
    if (!btn) return;
    const idx = Number(btn.dataset.aiRemoveImg || -1);
    if (idx >= 0) {
      attachedImages.splice(idx, 1);
      renderAttachedImages();
    }
  });

  clearBtn?.addEventListener("click", () => {
    promptInput.value = "";
    if (imageInput) imageInput.value = "";
    attachedImages = [];
    currentPlanId = null;
    renderAttachedImages();
    resultPanel.hidden = true;
  });

  planBtn.addEventListener("click", async () => {
    const promptText = String(promptInput.value || "").trim();
    if (!promptText && !attachedImages.length) {
      showToast("Vui lòng nhập yêu cầu hoặc đính kèm ít nhất 1 ảnh.", true);
      return;
    }
    planBtn.disabled = true;
    const oldLabel = planBtn.textContent;
    planBtn.textContent = "AI đang phân tích...";
    try {
      const data = await apiRequest("/api/ai/plan", {
        method: "POST",
        body: JSON.stringify({
          prompt: promptText,
          images: attachedImages,
          key_mode: keyModeSelect ? keyModeSelect.value : "auto",
        }),
      });
      renderAiPlanResult(data);
      await loadAiHistory();
    } catch (err) {
      showToast(err.message, true);
    } finally {
      planBtn.disabled = false;
      planBtn.textContent = oldLabel;
    }
  });

  executeBtn?.addEventListener("click", async () => {
    if (!currentPlanId) return;
    if (!window.confirm("Xác nhận thực thi các hành động đã đối soát lên hệ thống?")) return;
    executeBtn.disabled = true;
    try {
      const data = await apiRequest("/api/ai/execute", {
        method: "POST",
        body: JSON.stringify({ plan_id: currentPlanId }),
      });
      showToast(data.message || "Đã thực thi thành công.");
      if (statusBadge) statusBadge.textContent = "Đã thực thi";
      if (confirmRow) confirmRow.hidden = true;
      currentPlanId = null;
      await loadAiHistory();
      if (typeof syncStateFromServer === "function") {
        await syncStateFromServer({ silent: true });
      }
    } catch (err) {
      showToast(err.message, true);
      executeBtn.disabled = false;
    }
  });

  cancelBtn?.addEventListener("click", async () => {
    if (!currentPlanId) {
      resultPanel.hidden = true;
      return;
    }
    try {
      await apiRequest("/api/ai/cancel", {
        method: "POST",
        body: JSON.stringify({ plan_id: currentPlanId }),
        showBusy: false,
      });
      showToast("Đã hủy kế hoạch Trợ lý AI.");
    } catch (_err) {
      // Ignore cancel errors
    } finally {
      currentPlanId = null;
      resultPanel.hidden = true;
      await loadAiHistory();
    }
  });

  historyRefreshBtn?.addEventListener("click", () => {
    void loadAiHistory();
  });

  document.addEventListener("click", (event) => {
    if (event.target.closest('[data-menu="operations"]')) {
      syncAiPanelRoleUi();
      void loadMyCredential();
      void loadAiHistory();
    }
  });
})();


