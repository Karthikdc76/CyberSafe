/* Centralized API Configuration & fetch() Client for CyberSafe
   Framework-agnostic and ready for Java Spring Boot (or any compatible backend).
   No Django-specific dependencies or invented endpoints.
*/
(function (global) {
  "use strict";

  const API_CONFIG = {
    // Set window.CYBERSAFE_API_BASE_URL before loading api.js to point at another origin,
    // for example "http://localhost:8080" for a separate Spring Boot backend.
    BASE_URL: (global.CYBERSAFE_API_BASE_URL || "").replace(/\/+$/, ""),
    SEND_CREDENTIALS: true,
    // Optional token key for stateless auth (e.g., Spring Boot JWT).
    AUTH_TOKEN_STORAGE_KEY: "cybersafe_auth_token",
    // Optional CSRF cookie/header pair if the target backend enables cookie-based CSRF.
    CSRF_COOKIE_NAME: null,
    CSRF_HEADER_NAME: null,
    // Exact existing backend endpoint paths (no invented endpoints).
    ENDPOINTS: {
      health: "/api/health/",
      analyze: "/api/analyze/",
      deleteAnalysis: (id) => `/api/analyses/${encodeURIComponent(id)}/`,
      learningComplete: (slug) => `/learning/${encodeURIComponent(slug)}/complete/`,
      quizSubmit: "/quiz/submit/",
      certificateIssue: (attemptId) => `/quiz/result/${encodeURIComponent(attemptId)}/certificate/`,
      certificateDownload: (certificateId) => `/certificate/${encodeURIComponent(certificateId)}/download/`,
      certificateVerify: (code) => `/certificate/verify/${encodeURIComponent(code)}/`,
      login: "/login/",
      register: "/register/",
      logout: "/logout/",
      contact: "/contact/",
    },
  };

  function getCookie(name) {
    if (!name) return "";
    const parts = (document.cookie || "").split(";");
    for (let i = 0; i < parts.length; i += 1) {
      const part = parts[i].trim();
      if (part.startsWith(name + "=")) {
        return decodeURIComponent(part.slice(name.length + 1));
      }
    }
    return "";
  }

  function buildUrl(path) {
    if (/^https?:\/\//i.test(path)) return path;
    return API_CONFIG.BASE_URL + path;
  }

  function getAuthToken() {
    try {
      return localStorage.getItem(API_CONFIG.AUTH_TOKEN_STORAGE_KEY) || "";
    } catch (_err) {
      return "";
    }
  }

  function setAuthToken(token) {
    try {
      if (token) {
        localStorage.setItem(API_CONFIG.AUTH_TOKEN_STORAGE_KEY, token);
      } else {
        localStorage.removeItem(API_CONFIG.AUTH_TOKEN_STORAGE_KEY);
      }
    } catch (_err) {
      // Ignore storage quota/privacy mode errors cleanly
    }
  }

  function buildHeaders(extraHeaders, hasBody) {
    const headers = Object.assign(
      { Accept: "application/json" },
      extraHeaders || {}
    );
    if (hasBody && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }
    const token = getAuthToken();
    if (token && !headers["Authorization"]) {
      headers["Authorization"] = "Bearer " + token;
    }
    if (API_CONFIG.CSRF_COOKIE_NAME && API_CONFIG.CSRF_HEADER_NAME) {
      const csrfValue = getCookie(API_CONFIG.CSRF_COOKIE_NAME);
      if (csrfValue && !headers[API_CONFIG.CSRF_HEADER_NAME]) {
        headers[API_CONFIG.CSRF_HEADER_NAME] = csrfValue;
      }
    }
    return headers;
  }

  async function request(path, options) {
    const opts = options || {};
    const method = (opts.method || "GET").toUpperCase();
    const hasBody = opts.body !== undefined && opts.body !== null;
    const isFormData = typeof FormData !== "undefined" && opts.body instanceof FormData;
    const headers = buildHeaders(opts.headers, hasBody && !isFormData);

    const fetchOptions = {
      method,
      headers,
      credentials: API_CONFIG.SEND_CREDENTIALS ? "include" : "same-origin",
    };

    if (hasBody) {
      fetchOptions.body = isFormData || typeof opts.body === "string"
        ? opts.body
        : JSON.stringify(opts.body);
    }

    const response = await fetch(buildUrl(path), fetchOptions);
    const contentType = response.headers.get("content-type") || "";
    let data = null;

    if (response.status !== 204) {
      if (contentType.includes("application/json")) {
        data = await response.json();
      } else {
        data = await response.text();
      }
    }

    if (!response.ok) {
      const message =
        (data && typeof data === "object" && (data.error || data.message)) ||
        "Request failed with status " + response.status + ".";
      const error = new Error(message);
      error.status = response.status;
      error.data = data;
      throw error;
    }

    return data;
  }

  const CyberSafeAPI = {
    config: API_CONFIG,
    buildUrl,
    getAuthToken,
    setAuthToken,
    request,

    health() {
      return request(API_CONFIG.ENDPOINTS.health, { method: "GET" });
    },

    analyzeMessage(message, channel) {
      return request(API_CONFIG.ENDPOINTS.analyze, {
        method: "POST",
        body: { message, channel: channel || "auto" },
      });
    },

    deleteAnalysis(id) {
      return request(API_CONFIG.ENDPOINTS.deleteAnalysis(id), {
        method: "DELETE",
      });
    },

    toggleLearningComplete(slug) {
      return request(API_CONFIG.ENDPOINTS.learningComplete(slug), {
        method: "POST",
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
    },

    submitQuiz(answers) {
      return request(API_CONFIG.ENDPOINTS.quizSubmit, {
        method: "POST",
        body: { answers },
      });
    },

    issueCertificate(attemptId, recipientName) {
      return request(API_CONFIG.ENDPOINTS.certificateIssue(attemptId), {
        method: "POST",
        body: { recipient_name: recipientName },
      });
    },

    getCertificateDownloadUrl(certificateId) {
      return buildUrl(API_CONFIG.ENDPOINTS.certificateDownload(certificateId));
    },

    verifyCertificate(code) {
      return request(API_CONFIG.ENDPOINTS.certificateVerify(code), {
        method: "GET",
      });
    },

    login(credentials) {
      return request(API_CONFIG.ENDPOINTS.login, {
        method: "POST",
        body: credentials,
      });
    },

    register(payload) {
      return request(API_CONFIG.ENDPOINTS.register, {
        method: "POST",
        body: payload,
      });
    },

    logout() {
      return request(API_CONFIG.ENDPOINTS.logout, {
        method: "POST",
      });
    },

    submitContact(payload) {
      return request(API_CONFIG.ENDPOINTS.contact, {
        method: "POST",
        body: payload,
      });
    },
  };

  global.CYBERSAFE_API_CONFIG = API_CONFIG;
  global.CyberSafeAPI = CyberSafeAPI;
})(window);
