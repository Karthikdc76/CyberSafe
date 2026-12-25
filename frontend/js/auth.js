/* CyberSafe Authentication & Progress State Helper
   Decoupled from Django templates; communicates through window.CyberSafeAPI.
*/
(function (global) {
  "use strict";

  const USER_STORAGE_KEY = "cybersafe_auth_user";
  const COMPLETED_MODULES_KEY = "cybersafe_completed_modules";
  const LOCAL_HISTORY_KEY = "cybersafe_recent_analyses";
  const LAST_ATTEMPT_KEY = "cybersafe_last_quiz_attempt";

  function readJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (_err) {
      return fallback;
    }
  }

  function writeJson(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (_err) {
      // Ignore storage errors
    }
  }

  function getCurrentUser() {
    return readJson(USER_STORAGE_KEY, null);
  }

  function setCurrentUser(user) {
    if (!user) {
      try {
        localStorage.removeItem(USER_STORAGE_KEY);
      } catch (_err) {
        // ignore
      }
      if (global.CyberSafeAPI) global.CyberSafeAPI.setAuthToken("");
      return;
    }
    writeJson(USER_STORAGE_KEY, user);
  }

  function getDisplayName(user) {
    if (!user) return "";
    return (user.first_name || user.full_name || user.name || user.username || "Member").trim();
  }

  function getCompletedModules() {
    const arr = readJson(COMPLETED_MODULES_KEY, []);
    return Array.isArray(arr) ? arr : [];
  }

  function setCompletedModules(slugs) {
    const unique = Array.from(new Set(slugs));
    writeJson(COMPLETED_MODULES_KEY, unique);
    return unique;
  }

  function toggleLocalModuleComplete(slug) {
    const current = new Set(getCompletedModules());
    let completed = false;
    if (current.has(slug)) {
      current.delete(slug);
      completed = false;
    } else {
      current.add(slug);
      completed = true;
    }
    setCompletedModules(Array.from(current));
    return { completed, completedSlugs: Array.from(current) };
  }

  function getStoredAnalyses() {
    const list = readJson(LOCAL_HISTORY_KEY, []);
    return Array.isArray(list) ? list : [];
  }

  function saveStoredAnalysis(entry) {
    if (!entry) return;
    const list = getStoredAnalyses().filter((item) => item && item.id !== entry.id);
    list.unshift(entry);
    writeJson(LOCAL_HISTORY_KEY, list.slice(0, 12));
  }

  function removeStoredAnalysis(id) {
    const list = getStoredAnalyses().filter((item) => String(item.id) !== String(id));
    writeJson(LOCAL_HISTORY_KEY, list);
  }

  function getLastQuizAttempt() {
    try {
      const raw = sessionStorage.getItem(LAST_ATTEMPT_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (_err) {
      return null;
    }
  }

  function setLastQuizAttempt(attempt) {
    try {
      if (attempt) {
        sessionStorage.setItem(LAST_ATTEMPT_KEY, JSON.stringify(attempt));
      } else {
        sessionStorage.removeItem(LAST_ATTEMPT_KEY);
      }
    } catch (_err) {
      // ignore
    }
  }

  function createLogoutButton(className) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = className;
    btn.textContent = "Logout";
    btn.addEventListener("click", handleLogout);
    return btn;
  }

  function renderNavAuth() {
    const user = getCurrentUser();
    const desktopActions = document.querySelector("[data-nav-actions]");
    const mobileActions = document.querySelector("[data-mobile-nav-actions]");
    const ctaLink = document.querySelector("[data-cta-journey]");

    if (desktopActions) {
      desktopActions.innerHTML = "";
      if (user) {
        const pill = document.createElement("a");
        pill.href = "dashboard.html";
        pill.className = "nav-user-pill";
        const dot = document.createElement("span");
        dot.className = "nav-user-dot";
        dot.setAttribute("aria-hidden", "true");
        const label = document.createElement("span");
        label.textContent = getDisplayName(user);
        pill.appendChild(dot);
        pill.appendChild(label);
        desktopActions.appendChild(pill);
        desktopActions.appendChild(createLogoutButton("btn btn-ghost btn-sm"));
      } else {
        const loginLink = document.createElement("a");
        loginLink.href = "login.html";
        loginLink.className = "btn btn-ghost btn-sm";
        loginLink.textContent = "Login";
        const startLink = document.createElement("a");
        startLink.href = "register.html";
        startLink.className = "btn btn-primary btn-sm";
        startLink.textContent = "Get Started";
        desktopActions.appendChild(loginLink);
        desktopActions.appendChild(startLink);
      }
    }

    if (mobileActions) {
      mobileActions.innerHTML = "";
      if (user) {
        const dash = document.createElement("a");
        dash.href = "dashboard.html";
        dash.className = "btn btn-secondary btn-sm";
        dash.textContent = "Dashboard";
        mobileActions.appendChild(dash);
        mobileActions.appendChild(createLogoutButton("btn btn-ghost btn-sm"));
      } else {
        const loginLink = document.createElement("a");
        loginLink.href = "login.html";
        loginLink.className = "btn btn-secondary btn-sm";
        loginLink.textContent = "Login";
        const startLink = document.createElement("a");
        startLink.href = "register.html";
        startLink.className = "btn btn-primary btn-sm";
        startLink.textContent = "Get Started";
        mobileActions.appendChild(loginLink);
        mobileActions.appendChild(startLink);
      }
    }

    if (ctaLink) {
      ctaLink.setAttribute("href", user ? "learning.html" : "register.html");
    }
  }

  async function handleLogout() {
    try {
      if (global.CyberSafeAPI) {
        await global.CyberSafeAPI.logout();
      }
    } catch (_err) {
      // Clear local state cleanly even if backend session is already gone
    }
    setCurrentUser(null);
    if (global.CyberSafeUI && global.CyberSafeUI.setPendingFlash) {
      global.CyberSafeUI.setPendingFlash("info", "You have been signed out.");
    }
    window.location.href = "index.html";
  }

  function showFormError(container, message) {
    if (!container) return;
    container.textContent = message;
    container.hidden = false;
  }

  function clearFieldErrors(form) {
    form.querySelectorAll("[data-field-error]").forEach((el) => {
      el.textContent = "";
      el.hidden = true;
    });
  }

  function setFieldError(form, name, msg) {
    const el = form.querySelector(`[data-field-error="${name}"]`);
    if (el) {
      el.textContent = msg;
      el.hidden = false;
    }
  }

  function initLoginForm() {
    const form = document.querySelector("[data-login-form]");
    if (!form) return;
    if (getCurrentUser()) {
      window.location.href = "dashboard.html";
      return;
    }

    const nonFieldError = form.querySelector("[data-form-error]");
    const submitBtn = form.querySelector('button[type="submit"]');

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearFieldErrors(form);
      if (nonFieldError) nonFieldError.hidden = true;

      const username = (form.username.value || "").trim();
      const password = form.password.value || "";
      let valid = true;

      if (!username) {
        setFieldError(form, "username", "This field is required.");
        valid = false;
      }
      if (!password) {
        setFieldError(form, "password", "This field is required.");
        valid = false;
      }
      if (!valid) return;

      if (submitBtn) submitBtn.disabled = true;
      try {
        const res = await global.CyberSafeAPI.login({ username, password });
        if (res && typeof res === "object") {
          if (res.token) global.CyberSafeAPI.setAuthToken(res.token);
          const userObj = res.user || { username: res.username || username };
          setCurrentUser(userObj);
          const params = new URLSearchParams(window.location.search);
          const next = params.get("next");
          const safeNext = next && /^[a-z0-9\-._/?=&]+$/i.test(next) && !next.startsWith("//")
            ? next
            : "dashboard.html";
          if (global.CyberSafeUI && global.CyberSafeUI.setPendingFlash) {
            global.CyberSafeUI.setPendingFlash("success", "Welcome back, " + getDisplayName(userObj) + ".");
          }
          window.location.href = safeNext;
        } else {
          showFormError(
            nonFieldError,
            "Backend login endpoint did not return a JSON session payload. Connect the Spring Boot auth API to sign in."
          );
        }
      } catch (err) {
        showFormError(
          nonFieldError,
          err.message || "Unable to sign in. Please verify your credentials and backend connection."
        );
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });
  }

  function initRegisterForm() {
    const form = document.querySelector("[data-register-form]");
    if (!form) return;
    if (getCurrentUser()) {
      window.location.href = "dashboard.html";
      return;
    }

    const nonFieldError = form.querySelector("[data-form-error]");
    const submitBtn = form.querySelector('button[type="submit"]');

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearFieldErrors(form);
      if (nonFieldError) nonFieldError.hidden = true;

      const full_name = (form.full_name.value || "").trim();
      const username = (form.username.value || "").trim();
      const email = (form.email.value || "").trim().toLowerCase();
      const password1 = form.password1.value || "";
      const password2 = form.password2.value || "";
      let valid = true;

      if (full_name.length < 2) {
        setFieldError(form, "full_name", "Please enter your full name.");
        valid = false;
      }
      if (!username || !/^[\w.@+-]+$/.test(username)) {
        setFieldError(form, "username", "Enter a valid username using letters, digits, or @/./+/-/_.");
        valid = false;
      }
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        setFieldError(form, "email", "Enter a valid email address.");
        valid = false;
      }
      if (password1.length < 8) {
        setFieldError(form, "password1", "Your password must contain at least 8 characters.");
        valid = false;
      }
      if (password1 !== password2) {
        setFieldError(form, "password2", "The two password fields didn't match.");
        valid = false;
      }
      if (!valid) return;

      if (submitBtn) submitBtn.disabled = true;
      try {
        const res = await global.CyberSafeAPI.register({
          full_name,
          username,
          email,
          password1,
          password2,
          completed_modules: getCompletedModules(),
        });
        if (res && typeof res === "object") {
          if (res.token) global.CyberSafeAPI.setAuthToken(res.token);
          const userObj = res.user || { username, full_name, email };
          setCurrentUser(userObj);
          if (global.CyberSafeUI && global.CyberSafeUI.setPendingFlash) {
            global.CyberSafeUI.setPendingFlash("success", "Welcome to CyberSafe, " + getDisplayName(userObj) + ".");
          }
          window.location.href = "dashboard.html";
        } else {
          showFormError(
            nonFieldError,
            "Backend registration endpoint did not return a JSON response. Connect the Spring Boot auth API to complete registration."
          );
        }
      } catch (err) {
        showFormError(
          nonFieldError,
          err.message || "Unable to create account right now. Please try again."
        );
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });
  }

  global.CyberSafeAuth = {
    getCurrentUser,
    setCurrentUser,
    getDisplayName,
    getCompletedModules,
    setCompletedModules,
    toggleLocalModuleComplete,
    getStoredAnalyses,
    saveStoredAnalysis,
    removeStoredAnalysis,
    getLastQuizAttempt,
    setLastQuizAttempt,
    renderNavAuth,
    handleLogout,
    initLoginForm,
    initRegisterForm,
  };
})(window);
