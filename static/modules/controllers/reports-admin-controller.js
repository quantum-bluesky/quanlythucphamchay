import { escapeHtml } from "../utils.js";

export function registerReportsAdminControllerEvents(contract) {
  const {
    state,
    dom,
    actions,
    renderers,
  } = contract;

  async function applyReportFilters({ showSuccess = false } = {}) {
    state.pagination.reportProducts = 1;
    state.pagination.reportForecast = 1;
    await actions.refreshReportData();
    renderers.renderReports();
    if (showSuccess) {
      actions.showToast("Đã làm mới báo cáo.");
    }
  }

  async function onReportDateFilterChange() {
    if ((state.reportStartDate && !state.reportEndDate) || (!state.reportStartDate && state.reportEndDate)) {
      renderers.renderReports();
      return;
    }
    try {
      await applyReportFilters();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  }

  async function reloadLegacyAudit({ showSuccess = false } = {}) {
    try {
      await actions.refreshAdminLegacyAudit({ showErrorToast: false });
      renderers.renderAll();
      if (showSuccess) {
        actions.showToast("Đã làm mới legacy audit.");
      }
    } catch (error) {
      actions.showToast(error.message, true);
    }
  }

  function setLoginAccountType(accountType) {
    const cleanAccountType = String(accountType || "").trim() || "admin";
    state.admin = {
      ...(state.admin || {}),
      loginAccountType: cleanAccountType,
    };
    if (dom.adminUsernameInput) {
      dom.adminUsernameInput.value = "";
    }
    if (dom.adminQuickUserSelect) {
      dom.adminQuickUserSelect.value = cleanAccountType;
    }
  }

  dom.reportMonthInput.addEventListener("change", async (event) => {
    state.reportFocusMonth = event.target.value || new Date().toISOString().slice(0, 7);
    try {
      await applyReportFilters();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.reportRangeSelect.addEventListener("change", async (event) => {
    state.reportRangeMonths = Number(event.target.value || 6);
    try {
      await applyReportFilters();
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.reportStartDateInput.addEventListener("change", async (event) => {
    state.reportStartDate = event.target.value || "";
    await onReportDateFilterChange();
  });

  dom.reportEndDateInput.addEventListener("change", async (event) => {
    state.reportEndDate = event.target.value || "";
    await onReportDateFilterChange();
  });

  dom.reportReceiptSearchInput?.addEventListener("input", (event) => {
    state.reportReceiptSearchTerm = event.target.value || "";
    state.pagination.reportReceipts = 1;
    renderers.renderReports();
  });

  dom.refreshReportsButton.addEventListener("click", async () => {
    if ((state.reportStartDate && !state.reportEndDate) || (!state.reportStartDate && state.reportEndDate)) {
      actions.showToast("Cần chọn đủ Từ ngày và Đến ngày để lọc theo khoảng ngày.", true);
      return;
    }
    try {
      await applyReportFilters({ showSuccess: true });
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.clearReportDateFilterButton.addEventListener("click", async () => {
    state.reportStartDate = "";
    state.reportEndDate = "";
    try {
      await applyReportFilters({ showSuccess: true });
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.reportFiltersToggleButton.addEventListener("click", () => {
    state.reportFiltersCollapsed = !state.reportFiltersCollapsed;
    renderers.renderReportSections();
  });

  document.addEventListener("click", (event) => {
    const shortcutButton = event.target.closest("[data-report-shortcut]");
    if (!shortcutButton) return;
    const shortcut = shortcutButton.dataset.reportShortcut;
    if (["summary", "trend", "forecast", "audit"].includes(shortcut)) {
      actions.focusReportSection(shortcut);
    }
  });

  dom.adminLoginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const username = String(dom.adminUsernameInput?.value || "").trim();
    const accountType = String(dom.adminQuickUserSelect?.value || state.admin?.loginAccountType || "admin").trim() || "admin";
    setLoginAccountType(accountType);
    try {
      const data = await actions.apiRequest("/api/session/login", {
        method: "POST",
        body: JSON.stringify(username
          ? { username, password: dom.adminPasswordInput.value }
          : { account_type: accountType, password: dom.adminPasswordInput.value }),
      });
      actions.updateAdminSessionState(data);
      await actions.refreshData({ sessionAlreadyLoaded: true });
      const returnMenu = state.admin?.returnMenuAfterLogin || "inventory";
      state.admin.returnMenuAfterLogin = "";
      actions.switchMenu(returnMenu);
      actions.showToast(data.message);
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.adminQuickUserSelect?.addEventListener("change", (event) => {
    setLoginAccountType(event.target.value);
    dom.adminPasswordInput?.focus();
  });

  dom.adminSwitchUserSelect?.addEventListener("change", async (event) => {
    const accountType = String(event.target.value || "").trim();
    if (!accountType) {
      return;
    }
    setLoginAccountType(accountType);
    const returnMenu = state.activeMenu && state.activeMenu !== "login" ? state.activeMenu : "inventory";
    try {
      await actions.performSessionLogout("Đã đăng xuất. Nhập mật khẩu để chuyển tài khoản.", {
        returnMenuAfterLogin: returnMenu,
        targetMenu: "login",
        nextLoginAccountType: accountType,
        focusPassword: true,
      });
    } catch (error) {
      actions.showToast(error.message, true);
    } finally {
      event.target.value = "";
    }
  });

  dom.adminLogoutButton.addEventListener("click", async () => {
    if (state.admin?.authenticated) {
      await actions.performSessionLogout();
      return;
    }
    actions.switchMenu("admin");
  });

  dom.adminLegacyAuditRefreshButton?.addEventListener("click", async () => {
    await reloadLegacyAudit({ showSuccess: true });
  });

  dom.adminLegacyApplySafeFixesButton?.addEventListener("click", async () => {
    const warning = [
      "Áp dụng fix legacy an toàn?",
      "App sẽ chỉ backfill các timestamp chắc chắn như paid_at hoặc received_at/pad_at fallback.",
      "Không tự gắn receipt hay đơn nguồn nếu chưa có bằng chứng chắc chắn.",
    ].join("\n");
    if (!window.confirm(warning)) {
      return;
    }
    try {
      const data = await actions.apiRequest("/api/admin/legacy-audit/apply-safe-fixes", {
        method: "POST",
        body: JSON.stringify({}),
      });
      await actions.refreshData();
      state.adminLegacyAudit = data.audit || null;
      renderers.renderAll();
      actions.showToast(data.message);
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  const mailConfigForm = document.getElementById("adminMailConfigForm");
  const mailConfigStatus = document.getElementById("adminMailConfigStatus");
  const mailPasswordState = document.getElementById("adminMailPasswordState");
  const mailSaveButton = document.getElementById("adminMailConfigSaveButton");
  const mailReloadButton = document.getElementById("adminMailConfigReloadButton");
  const mailTestButton = dom.adminTestMailButton;
  const mailResultBox = dom.adminTestMailStatus?.closest("#adminTestMailResult");
  let mailConfigLoading = false;

  function setMailField(name, value) {
    const field = mailConfigForm?.elements.namedItem(name);
    if (!field) return;
    if (field.type === "checkbox") field.checked = Boolean(value);
    else field.value = String(value ?? "");
  }

  function renderMailSummary(config = {}, environment = "—", testedAt = "—") {
    const values = {
      "tested-at": testedAt,
      environment: environment || "—",
      server: config.smtp_host ? `${config.smtp_host}:${config.smtp_port || "—"}` : "—",
      security: `${config.use_ssl ? "SSL/TLS" : config.use_tls ? "STARTTLS" : "Không mã hóa"} / cổng ${config.smtp_port || "—"}`,
      from: config.from_email || "—",
      recipients: Array.isArray(config.to_emails) && config.to_emails.length
        ? `${config.to_emails.join(", ")} (${config.to_emails.length})`
        : "Không có người nhận được cấu hình",
    };
    Object.entries(values).forEach(([key, value]) => {
      const target = mailResultBox?.querySelector(`[data-mail-result="${key}"]`);
      if (target) target.textContent = value;
    });
  }

  function fillMailConfig(config = {}, environment = "—") {
    setMailField("enabled", config.enabled);
    setMailField("smtp_host", config.smtp_host);
    setMailField("smtp_port", config.smtp_port || 587);
    setMailField("username", config.username);
    setMailField("password", "");
    setMailField("from_email", config.from_email);
    setMailField("to_emails", Array.isArray(config.to_emails) ? config.to_emails.join("\n") : "");
    setMailField("subject_prefix", config.subject_prefix);
    setMailField("use_tls", config.use_tls);
    setMailField("use_ssl", config.use_ssl);
    if (mailPasswordState) {
      mailPasswordState.textContent = config.has_password
        ? "Đã có mật khẩu SMTP lưu trong cấu hình. Để trống ô mật khẩu để giữ nguyên."
        : "Chưa có mật khẩu SMTP được lưu.";
    }
    renderMailSummary(config, environment);
  }

  async function loadMailConfig() {
    if (mailConfigLoading) return;
    mailConfigLoading = true;
    if (mailConfigStatus) mailConfigStatus.textContent = "Đang tải cấu hình mail từ máy chủ...";
    if (mailReloadButton) mailReloadButton.disabled = true;
    try {
      const payload = await actions.apiRequest("/api/admin/mail-config", { showBusy: false });
      fillMailConfig(payload.mail, payload.environment);
      if (mailConfigStatus) {
        mailConfigStatus.textContent = `Đã tải cấu hình mail hiện hành từ môi trường ${payload.environment || "không xác định"}.`;
      }
      if (mailTestButton) mailTestButton.disabled = false;
      if (mailResultBox) mailResultBox.dataset.state = "ready";
    } catch (error) {
      if (mailTestButton) mailTestButton.disabled = true;
      if (mailConfigStatus) {
        const reason = error.status === 401
          ? "Phiên Master Admin chưa đăng nhập hoặc đã hết hạn. Hãy đăng nhập lại rồi tải cấu hình."
          : error.status === 403
            ? "Tài khoản hiện tại không có quyền xem cấu hình mail. Hãy dùng Master Admin."
            : `Không tải được cấu hình mail: ${error.message}`;
        mailConfigStatus.textContent = reason;
      }
    } finally {
      mailConfigLoading = false;
      if (mailReloadButton) mailReloadButton.disabled = false;
    }
  }

  mailReloadButton?.addEventListener("click", () => {
    void loadMailConfig();
  });

  const adminViewSection = document.querySelector('[data-menu-section="admin"]');
  if (adminViewSection && typeof MutationObserver !== "undefined") {
    new MutationObserver(() => {
      if (adminViewSection.classList.contains("is-active") && state.admin?.isAdmin) void loadMailConfig();
    }).observe(adminViewSection, { attributes: true, attributeFilter: ["class"] });
  }

  document.addEventListener("click", (event) => {
    if (event.target.closest('[data-menu="admin"]') && state.admin?.isAdmin) {
      void loadMailConfig();
    }
  });

  mailConfigForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(mailConfigForm);
    const data = {
      enabled: mailConfigForm.elements.namedItem("enabled").checked,
      smtp_host: String(formData.get("smtp_host") || "").trim(),
      smtp_port: Number(formData.get("smtp_port") || 587),
      username: String(formData.get("username") || "").trim(),
      password: String(formData.get("password") || ""),
      from_email: String(formData.get("from_email") || "").trim(),
      to_emails: String(formData.get("to_emails") || "").split(/[\n,;]+/).map((email) => email.trim()).filter(Boolean),
      subject_prefix: String(formData.get("subject_prefix") || "").trim(),
      use_tls: mailConfigForm.elements.namedItem("use_tls").checked,
      use_ssl: mailConfigForm.elements.namedItem("use_ssl").checked,
    };
    if (mailSaveButton) mailSaveButton.disabled = true;
    if (mailConfigStatus) mailConfigStatus.textContent = "Đang lưu cấu hình mail...";
    try {
      const payload = await actions.apiRequest("/api/admin/mail-config", {
        method: "POST",
        body: JSON.stringify(data),
        showBusy: false,
      });
      fillMailConfig(payload.mail, payload.environment);
      if (mailConfigStatus) mailConfigStatus.textContent = payload.message || "Đã lưu cấu hình gửi mail.";
      if (mailResultBox) mailResultBox.dataset.state = "ready";
      actions.showToast(payload.message || "Đã lưu cấu hình gửi mail.");
    } catch (error) {
      if (mailConfigStatus) mailConfigStatus.textContent = error.message;
      actions.showToast(error.message, true);
    } finally {
      if (mailSaveButton) mailSaveButton.disabled = false;
    }
  });

  mailConfigForm?.elements.namedItem("use_tls")?.addEventListener("change", (event) => {
    if (event.target.checked) mailConfigForm.elements.namedItem("use_ssl").checked = false;
  });
  mailConfigForm?.elements.namedItem("use_ssl")?.addEventListener("change", (event) => {
    if (event.target.checked) mailConfigForm.elements.namedItem("use_tls").checked = false;
  });

  // #Issue144: Send the test message only to server-side configured recipients.
  dom.adminTestMailButton?.addEventListener("click", async () => {
    if (!window.confirm("Gửi email thử đến toàn bộ người nhận trong cấu hình mail hiện tại?")) {
      return;
    }
    const button = dom.adminTestMailButton;
    const status = dom.adminTestMailStatus;
    const renderResult = (result = {}) => {
      renderMailSummary(result, result.environment, result.tested_at ? new Date(result.tested_at).toLocaleString("vi-VN") : "—");
    };
    button.disabled = true;
    button.textContent = "Đang gửi...";
    if (mailResultBox) mailResultBox.dataset.state = "sending";
    if (status) status.textContent = "Đang gửi email thử đến người nhận đã cấu hình...";
    try {
      const data = await actions.apiRequest("/api/admin/test-mail", {
        method: "POST",
        body: JSON.stringify({}),
        showBusy: false,
      });
      renderResult(data.result);
      if (mailResultBox) mailResultBox.dataset.state = data.result?.status || "sent";
      if (status) {
        status.textContent = `${data.message} Số người nhận: ${data.result?.recipient_count ?? 0}. Email có thể cần thêm thời gian để tới hộp thư.`;
      }
      actions.showToast(data.message);
    } catch (error) {
      renderResult(error.payload?.result);
      if (mailResultBox) mailResultBox.dataset.state = error.payload?.result?.status || "failed";
      if (status) status.textContent = error.message;
      actions.showToast(error.message, true);
    } finally {
      button.disabled = false;
      button.textContent = "Gửi email thử";
    }
  });

  // #Issue200: Quản lý cấu hình kết nối AI (Master Admin) & phân quyền Trợ lý AI theo từng user
  const aiConfigForm = document.getElementById("adminAiConfigForm");
  const aiConfigStatus = document.getElementById("adminAiConfigStatus");
  const aiKeyState = document.getElementById("adminAiKeyState");
  const aiSaveButton = document.getElementById("adminAiConfigSaveButton");
  const aiReloadButton = document.getElementById("adminAiConfigReloadButton");
  const aiTestButton = document.getElementById("adminAiTestButton");
  const aiUsersList = document.getElementById("adminAiUsersList");
  const aiUsersSaveButton = document.getElementById("adminAiUsersSaveButton");
  const aiUsersStatus = document.getElementById("adminAiUsersStatus");
  let aiConfigLoading = false;

  function setAiField(name, value) {
    const field = aiConfigForm?.elements.namedItem(name);
    if (!field) return;
    if (field.type === "checkbox") field.checked = Boolean(value);
    else field.value = String(value ?? "");
  }

  function renderAiUsersList(users = []) {
    if (!aiUsersList) return;
    const rows = Array.isArray(users) ? users : [];
    if (!rows.length) {
      aiUsersList.innerHTML = '<div class="empty-state">Chưa có tài khoản nhân viên nào trong cấu hình.</div>';
      return;
    }
    aiUsersList.innerHTML = rows.map((u) => {
      const uname = String(u.username || "").trim();
      const perms = Array.isArray(u.permissions) ? u.permissions.filter((p) => p !== "ai_assistant_use") : [];
      const permLabel = perms.length ? perms.join(", ") : "Quyền nghiệp vụ cơ bản";
      return `
        <article class="report-card">
          <div class="report-card-head">
            <label class="checkbox-label" style="margin:0;">
              <input type="checkbox" data-ai-user-toggle="${escapeHtml(uname)}" ${u.ai_enabled ? "checked" : ""}>
              <strong>${escapeHtml(uname)}</strong>
            </label>
            <span class="status-pill ${u.ai_enabled ? "paid" : "draft"}">${u.ai_enabled ? "Được dùng AI" : "Tắt AI"}</span>
          </div>
          <div class="report-card-row">
            <span>Phạm vi quyền: ${escapeHtml(permLabel)}</span>
          </div>
        </article>
      `;
    }).join("");
  }

  function fillAiConfig(ai = {}, users = [], environment = "—") {
    setAiField("enabled", ai.enabled);
    setAiField("provider", ai.provider || "gemini");
    setAiField("base_url", ai.base_url || "https://generativelanguage.googleapis.com/v1beta");
    setAiField("model", ai.model || "gemini-2.5-flash");
    setAiField("api_key", "");
    setAiField("timeout_seconds", ai.timeout_seconds || 35);
    setAiField("max_actions_per_request", ai.max_actions_per_request || 10);
    if (aiKeyState) {
      if (ai.api_key_source === "env") {
        aiKeyState.textContent = "Đang dùng API Key từ biến môi trường AI_API_KEY của server (ưu tiên cao nhất).";
      } else if (ai.has_api_key) {
        aiKeyState.textContent = "Đã lưu API Key trong cấu hình runtime. Để trống ô khóa để giữ nguyên.";
      } else {
        aiKeyState.textContent = "Chưa có API Key. Hãy nhập API Key Gemini hoặc đặt biến môi trường AI_API_KEY.";
      }
    }
    if (aiConfigStatus) {
      aiConfigStatus.textContent = `Đã tải cấu hình AI hiện hành (${environment || "—"}).`;
    }
    renderAiUsersList(users);
  }

  async function loadAiConfig() {
    if (!aiConfigForm || aiConfigLoading) return;
    aiConfigLoading = true;
    if (aiConfigStatus) aiConfigStatus.textContent = "Đang tải cấu hình AI từ máy chủ...";
    try {
      const payload = await actions.apiRequest("/api/admin/ai-config", { showBusy: false });
      fillAiConfig(payload.ai, payload.users, payload.environment);
    } catch (error) {
      if (aiConfigStatus) aiConfigStatus.textContent = `Không tải được cấu hình AI: ${error.message}`;
    } finally {
      aiConfigLoading = false;
    }
  }

  aiConfigForm?.elements.namedItem("provider")?.addEventListener("change", (event) => {
    const provider = String(event.target.value || "gemini");
    const baseInput = aiConfigForm.elements.namedItem("base_url");
    const modelInput = aiConfigForm.elements.namedItem("model");
    if (provider === "gemini") {
      if (baseInput) baseInput.value = "https://generativelanguage.googleapis.com/v1beta";
      if (modelInput && (!modelInput.value || modelInput.value === "gpt-4o-mini")) modelInput.value = "gemini-2.5-flash";
    } else {
      if (baseInput) baseInput.value = "https://api.openai.com/v1";
      if (modelInput && (!modelInput.value || modelInput.value === "gemini-2.5-flash")) modelInput.value = "gpt-4o-mini";
    }
  });

  aiReloadButton?.addEventListener("click", () => {
    void loadAiConfig();
  });

  if (adminViewSection && typeof MutationObserver !== "undefined") {
    new MutationObserver(() => {
      if (adminViewSection.classList.contains("is-active") && state.admin?.isAdmin) void loadAiConfig();
    }).observe(adminViewSection, { attributes: true, attributeFilter: ["class"] });
  }

  document.addEventListener("click", (event) => {
    if (event.target.closest('[data-menu="admin"]') && state.admin?.isAdmin) {
      void loadAiConfig();
    }
  });

  aiConfigForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (aiSaveButton) aiSaveButton.disabled = true;
    try {
      const fd = new FormData(aiConfigForm);
      const data = await actions.apiRequest("/api/admin/ai-config", {
        method: "PUT",
        body: JSON.stringify({
          enabled: Boolean(aiConfigForm.elements.namedItem("enabled")?.checked),
          provider: String(fd.get("provider") || "gemini"),
          base_url: String(fd.get("base_url") || "").trim(),
          model: String(fd.get("model") || "").trim(),
          api_key: String(fd.get("api_key") || "").trim(),
          timeout_seconds: Number(fd.get("timeout_seconds") || 35),
          max_actions_per_request: Number(fd.get("max_actions_per_request") || 10),
        }),
        showBusy: false,
      });
      fillAiConfig(data.ai, data.users, data.environment);
      if (aiConfigStatus) aiConfigStatus.textContent = data.message || "Đã lưu cấu hình Trợ lý AI.";
      actions.showToast(data.message || "Đã lưu cấu hình Trợ lý AI.");
    } catch (error) {
      if (aiConfigStatus) aiConfigStatus.textContent = error.message;
      actions.showToast(error.message, true);
    } finally {
      if (aiSaveButton) aiSaveButton.disabled = false;
    }
  });

  aiTestButton?.addEventListener("click", async () => {
    aiTestButton.disabled = true;
    const oldText = aiTestButton.textContent;
    aiTestButton.textContent = "Đang kiểm tra...";
    if (aiConfigStatus) aiConfigStatus.textContent = "Đang kiểm tra kết nối tới máy chủ AI...";
    try {
      const data = await actions.apiRequest("/api/admin/ai-config/test", {
        method: "POST",
        body: JSON.stringify({}),
        showBusy: false,
      });
      if (aiConfigStatus) aiConfigStatus.textContent = data.message || "Kết nối AI thành công.";
      actions.showToast(data.message || "Kết nối AI thành công.");
    } catch (error) {
      if (aiConfigStatus) aiConfigStatus.textContent = error.message;
      actions.showToast(error.message, true);
    } finally {
      aiTestButton.disabled = false;
      aiTestButton.textContent = oldText;
    }
  });

  aiUsersSaveButton?.addEventListener("click", async () => {
    if (!aiUsersList) return;
    aiUsersSaveButton.disabled = true;
    try {
      const toggles = Array.from(aiUsersList.querySelectorAll("[data-ai-user-toggle]")).map((el) => ({
        username: el.dataset.aiUserToggle,
        ai_enabled: Boolean(el.checked),
      }));
      const data = await actions.apiRequest("/api/admin/ai-users", {
        method: "PUT",
        body: JSON.stringify({ users: toggles }),
        showBusy: false,
      });
      renderAiUsersList(data.users);
      if (aiUsersStatus) aiUsersStatus.textContent = data.message || "Đã lưu phân quyền AI.";
      actions.showToast(data.message || "Đã lưu phân quyền AI.");
    } catch (error) {
      if (aiUsersStatus) aiUsersStatus.textContent = error.message;
      actions.showToast(error.message, true);
    } finally {
      aiUsersSaveButton.disabled = false;
    }
  });

  dom.adminModulePanel.addEventListener("click", async (event) => {
    const formatMap = {
      products: document.getElementById("adminMasterFormatProducts"),
      customers: document.getElementById("adminMasterFormatCustomers"),
      suppliers: document.getElementById("adminMasterFormatSuppliers"),
    };
    const getMasterFormat = (entity) => {
      const value = String(formatMap[entity]?.value || "json").toLowerCase();
      return value === "csv" ? "csv" : "json";
    };
    const hasExpectedExtension = (fileName, format) => {
      const name = String(fileName || "").toLowerCase();
      if (format === "csv") {
        return name.endsWith(".csv");
      }
      return name.endsWith(".json");
    };

    const legacyActionButton = event.target.closest("[data-admin-legacy-action]");
    if (legacyActionButton) {
      const action = legacyActionButton.dataset.adminLegacyAction;
      const purchaseId = legacyActionButton.dataset.purchaseId || "";
      if (action === "open-purchase") {
        try {
          actions.openPurchaseDocumentById(purchaseId);
        } catch (error) {
          actions.showToast(error.message, true);
        }
        return;
      }

      if (action === "repair-cancel" || action === "repair-delete") {
        const verb = action === "repair-delete" ? "xóa" : "hủy";
        const warning = [
          `${verb === "xóa" ? "Xóa" : "Hủy"} phiếu legacy này?`,
          "Chỉ tiếp tục nếu bạn đã xác nhận đây là record lỗi và không còn giá trị vận hành.",
        ].join("\n");
        if (!window.confirm(warning)) {
          return;
        }
        try {
          const data = await actions.apiRequest("/api/purchases/repair", {
            method: "POST",
            body: JSON.stringify({
              purchase_id: purchaseId,
              action: action === "repair-delete" ? "delete" : "cancel",
            }),
          });
          await actions.refreshData();
          await actions.refreshAdminLegacyAudit({ showErrorToast: false });
          renderers.renderAll();
          actions.showToast(data.message);
        } catch (error) {
          actions.showToast(error.message, true);
        }
        return;
      }

      if (action === "attach-receipt") {
        const input = dom.adminModulePanel.querySelector(`[data-admin-legacy-receipt-input="${purchaseId}"]`);
        const receiptCode = String(input?.value || "").trim();
        if (!receiptCode) {
          actions.showToast("Hãy nhập receipt_code trước khi gắn.", true);
          return;
        }
        const warning = [
          `Gắn receipt ${receiptCode} cho phiếu nhập ${purchaseId}?`,
          "Chỉ tiếp tục nếu đã đối chiếu đúng nhà cung cấp và chứng từ nhập kho tương ứng.",
        ].join("\n");
        if (!window.confirm(warning)) {
          return;
        }
        try {
          const data = await actions.apiRequest("/api/admin/legacy-audit/link-purchase-receipt", {
            method: "POST",
            body: JSON.stringify({
              purchase_id: purchaseId,
              receipt_code: receiptCode,
            }),
          });
          if (input) {
            input.value = "";
          }
          await actions.refreshData();
          state.adminLegacyAudit = data.audit || null;
          renderers.renderAll();
          actions.showToast(data.message);
        } catch (error) {
          actions.showToast(error.message, true);
        }
        return;
      }

      if (action === "attach-source") {
        const input = dom.adminModulePanel.querySelector(`[data-admin-legacy-source-input="${purchaseId}"]`);
        const cartId = String(input?.value || "").trim();
        if (!cartId) {
          actions.showToast("Hãy nhập cart_id trước khi gắn đơn nguồn.", true);
          return;
        }
        const warning = [
          `Gắn đơn nguồn ${cartId} cho phiếu nhập ${purchaseId}?`,
          "Chỉ tiếp tục nếu bạn chắc chắn đây là đơn thiếu hàng đã tạo ra phiếu nhập này.",
        ].join("\n");
        if (!window.confirm(warning)) {
          return;
        }
        try {
          const data = await actions.apiRequest("/api/admin/legacy-audit/link-purchase-source", {
            method: "POST",
            body: JSON.stringify({
              purchase_id: purchaseId,
              cart_id: cartId,
            }),
          });
          if (input) {
            input.value = "";
          }
          await actions.refreshData();
          state.adminLegacyAudit = data.audit || null;
          renderers.renderAll();
          actions.showToast(data.message);
        } catch (error) {
          actions.showToast(error.message, true);
        }
        return;
      }
    }

    const exportButton = event.target.closest("[data-admin-export]");
    if (exportButton) {
      const entity = exportButton.dataset.adminExport;
      const format = getMasterFormat(entity);
      try {
        await actions.downloadAdminFile(`/api/admin/export/${entity}?format=${format}`, `${entity}-master.${format}`);
        actions.showToast("Đã tải file master.");
      } catch (error) {
        actions.showToast(error.message, true);
      }
      return;
    }

    const importButton = event.target.closest("[data-admin-import]");
    if (importButton) {
      const entity = importButton.dataset.adminImport;
      const inputMap = {
        products: document.getElementById("adminImportProductsFile"),
        customers: document.getElementById("adminImportCustomersFile"),
        suppliers: document.getElementById("adminImportSuppliersFile"),
      };
      const fileInput = inputMap[entity];
      const file = fileInput?.files?.[0];
      if (!file) {
        actions.showToast("Hãy chọn file import trước.", true);
        return;
      }
      try {
        const format = getMasterFormat(entity);
        if (!hasExpectedExtension(file.name, format)) {
          actions.showToast(`File không đúng định dạng đã chọn (${format.toUpperCase()}).`, true);
          return;
        }
        const rawText = await actions.readFileAsText(file);
        const warning = [
          `Import master data cho ${entity}?`,
          "Dữ liệu trùng tên sẽ được cập nhật.",
          "Sản phẩm/khách hàng/nhà cung cấp đã xóa có thể được khôi phục nếu trùng với file nhập.",
        ].join("\n");
        if (!window.confirm(warning)) {
          return;
        }
        let requestBody = {};
        if (format === "csv") {
          requestBody = {
            format: "csv",
            content: rawText,
          };
        } else {
          const payload = JSON.parse(rawText);
          const sourceEntityType = String(payload.entity_type || "").trim().toLowerCase();
          if (sourceEntityType && sourceEntityType !== entity) {
            actions.showToast(
              `File JSON thuộc loại '${sourceEntityType}', không khớp '${entity}'.`,
              true,
            );
            return;
          }
          if (!Array.isArray(payload.records) || payload.records.length === 0) {
            actions.showToast("File JSON không có records hợp lệ để import.", true);
            return;
          }
          requestBody = {
            format: "json",
            entity_type: sourceEntityType,
            records: payload.records || [],
          };
        }
        const data = await actions.apiRequest(`/api/admin/import/${entity}`, {
          method: "POST",
          body: JSON.stringify(requestBody),
        });
        fileInput.value = "";
        await actions.refreshData();
        actions.showToast(`${data.message} Created ${data.result.created}, updated ${data.result.updated}, restored ${data.result.restored}.`);
      } catch (error) {
        actions.showToast(error.message, true);
      }
    }
  });

  dom.adminBackupButton.addEventListener("click", async () => {
    try {
      await actions.downloadAdminFile("/api/admin/backup", "inventory-backup.db");
      actions.showToast("Đã tải file backup database.");
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.adminRestoreButton.addEventListener("click", async () => {
    const file = dom.adminRestoreDbFile.files?.[0];
    if (!file) {
      actions.showToast("Hãy chọn file database để restore.", true);
      return;
    }
    const warning = [
      "Restore database toàn hệ thống?",
      "Toàn bộ dữ liệu hiện tại sẽ bị ghi đè.",
      "Chỉ tiếp tục nếu bạn chắc chắn file restore là bản sao đúng.",
    ].join("\n");
    if (!window.confirm(warning)) {
      return;
    }
    try {
      const contentBase64 = await actions.readFileAsBase64(file);
      const data = await actions.apiRequest("/api/admin/restore", {
        method: "POST",
        body: JSON.stringify({
          filename: file.name,
          content_base64: contentBase64,
        }),
      });
      dom.adminRestoreDbFile.value = "";
      await actions.refreshData();
      actions.showToast(`${data.message} Backup trước restore: ${data.previous_backup}`);
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.expenseForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const expenseDate = String(dom.expenseDateInput?.value || "").trim();
    const category = String(dom.expenseCategoryInput?.value || "").trim();
    const amount = Number(dom.expenseAmountInput?.value || 0);
    const note = String(dom.expenseNoteInput?.value || "").trim();
    if (!expenseDate || !category || !Number.isFinite(amount) || amount <= 0) {
      actions.showToast("Vui lòng nhập ngày chi, danh mục và số tiền > 0.", true);
      return;
    }
    try {
      const data = await actions.apiRequest("/api/expenses", {
        method: "POST",
        body: JSON.stringify({
          expense_date: expenseDate,
          category,
          amount,
          note,
        }),
      });
      if (dom.expenseCategoryInput) dom.expenseCategoryInput.value = "ship";
      if (dom.expenseAmountInput) dom.expenseAmountInput.value = "";
      if (dom.expenseNoteInput) dom.expenseNoteInput.value = "";
      await actions.refreshReportData();
      renderers.renderReports();
      actions.showToast(data.message || "Đã thêm chi phí vận hành.");
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });

  dom.reportExpenseList?.addEventListener("click", async (event) => {
    const deleteBtn = event.target.closest("[data-delete-expense-id]");
    if (!deleteBtn) return;
    const expenseId = String(deleteBtn.dataset.deleteExpenseId || "").trim();
    if (!expenseId) return;
    if (!window.confirm("Xóa khoản chi phí vận hành này?")) {
      return;
    }
    try {
      const data = await actions.apiRequest(`/api/expenses/${encodeURIComponent(expenseId)}`, {
        method: "DELETE",
      });
      await actions.refreshReportData();
      renderers.renderReports();
      actions.showToast(data.message || "Đã xóa chi phí vận hành.");
    } catch (error) {
      actions.showToast(error.message, true);
    }
  });
}
