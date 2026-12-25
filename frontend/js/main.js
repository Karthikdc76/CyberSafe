/* CyberSafe Main Frontend Script — Pure Vanilla JavaScript
   Preserves all original interactions, animations, validation, and strict DOM escaping.
*/
(function (global) {
  "use strict";

  const FLASH_STORAGE_KEY = "cybersafe_pending_flash";
  const DATA = global.CYBERSAFE_DATA || {
    passPercentage: 70,
    sampleMessages: [],
    learningModules: [],
    quizQuestions: [],
  };
  const API = global.CyberSafeAPI;
  const Auth = global.CyberSafeAuth;
  const prefersReduced =
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (typeof text === "string") node.textContent = text;
    return node;
  }

  function createArrowSvg(size, strokeWidth) {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "btn-icon-arrow");
    svg.setAttribute("width", String(size || 14));
    svg.setAttribute("height", String(size || 14));
    svg.setAttribute("viewBox", "0 0 16 16");
    svg.setAttribute("fill", "none");
    svg.setAttribute("aria-hidden", "true");
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d", "M3.5 8H12.5M9 4.5L12.5 8L9 11.5");
    path.setAttribute("stroke", "currentColor");
    path.setAttribute("stroke-width", String(strokeWidth || 1.5));
    path.setAttribute("stroke-linecap", "round");
    path.setAttribute("stroke-linejoin", "round");
    svg.appendChild(path);
    return svg;
  }

  function createCheckSvg() {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("width", "12");
    svg.setAttribute("height", "12");
    svg.setAttribute("viewBox", "0 0 16 16");
    svg.setAttribute("fill", "none");
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d", "M3.5 8.2L6.5 11.2L12.5 5");
    path.setAttribute("stroke", "currentColor");
    path.setAttribute("stroke-width", "2");
    path.setAttribute("stroke-linecap", "round");
    path.setAttribute("stroke-linejoin", "round");
    svg.appendChild(path);
    return svg;
  }

  /* 0. Flash Messages Helper */
  function setPendingFlash(type, text) {
    try {
      sessionStorage.setItem(FLASH_STORAGE_KEY, JSON.stringify({ type, text }));
    } catch (_err) {
      // ignore
    }
  }

  function showFlash(type, text) {
    const main = document.querySelector("main.page-shell");
    if (!main || !text) return;
    let wrap = main.querySelector(".messages-wrap");
    if (!wrap) {
      const container = el("div", "container");
      wrap = el("div", "messages-wrap");
      wrap.setAttribute("role", "status");
      wrap.setAttribute("aria-live", "polite");
      container.appendChild(wrap);
      main.prepend(container);
    }
    const levelClass = type === "success" ? "is-success" : type === "error" ? "is-error" : "is-info";
    const banner = el("div", "flash-banner " + levelClass);
    banner.appendChild(el("span", "", text));
    const closeBtn = el("button", "flash-close", "\u00d7");
    closeBtn.type = "button";
    closeBtn.setAttribute("aria-label", "Dismiss notification");
    closeBtn.addEventListener("click", () => banner.remove());
    banner.appendChild(closeBtn);
    wrap.appendChild(banner);
  }

  function consumePendingFlash() {
    try {
      const raw = sessionStorage.getItem(FLASH_STORAGE_KEY);
      if (!raw) return;
      sessionStorage.removeItem(FLASH_STORAGE_KEY);
      const parsed = JSON.parse(raw);
      if (parsed && parsed.text) showFlash(parsed.type || "info", parsed.text);
    } catch (_err) {
      // ignore
    }
  }

  global.CyberSafeUI = { setPendingFlash, showFlash };

  /* 1. Sticky Navbar Scrolled State */
  function initHeader() {
    const header = document.querySelector("[data-site-header]");
    if (header) {
      const onScroll = () => {
        header.classList.toggle("is-scrolled", window.scrollY > 20);
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      onScroll();
    }

    /* 2. Mobile Navigation Drawer */
    const navToggle = document.querySelector("[data-nav-toggle]");
    const mobileDrawer = document.querySelector("[data-mobile-drawer]");
    if (navToggle && mobileDrawer) {
      navToggle.addEventListener("click", () => {
        const open = mobileDrawer.classList.toggle("is-open");
        navToggle.setAttribute("aria-expanded", String(open));
      });
      mobileDrawer.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", () => {
          mobileDrawer.classList.remove("is-open");
          navToggle.setAttribute("aria-expanded", "false");
        });
      });
    }

    document.querySelectorAll("[data-current-year]").forEach((node) => {
      node.textContent = String(new Date().getFullYear());
    });

    if (Auth) Auth.renderNavAuth();
  }

  /* 3. Scroll Reveal Observer */
  function observeReveals(root) {
    const nodes = (root || document).querySelectorAll(".reveal:not(.is-visible)");
    if (prefersReduced || !("IntersectionObserver" in window)) {
      nodes.forEach((node) => node.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    nodes.forEach((node) => observer.observe(node));
  }

  /* 4. Flash Banner Dismiss */
  function initFlashDismiss() {
    document.querySelectorAll("[data-flash-close]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const banner = btn.closest(".flash-banner");
        if (banner) banner.remove();
      });
    });
  }

  /* 5. AI Scam Message Analyzer Widget */
  function initAnalyzers() {
    document.querySelectorAll("[data-analyzer]").forEach((root) => {
      const textarea = root.querySelector("[data-analyzer-input]");
      const charCounter = root.querySelector("[data-char-count]");
      const analyzeBtn = root.querySelector("[data-analyze-btn]");
      const clearBtn = root.querySelector("[data-clear-btn]");
      const errorBox = root.querySelector("[data-analyzer-error]");
      const loadingBox = root.querySelector("[data-analyzer-loading]");
      const resultBox = root.querySelector("[data-analyzer-result]");
      const channelButtons = root.querySelectorAll("[data-channel]");
      const sampleButtons = root.querySelectorAll("[data-sample-text]");
      let selectedChannel = "auto";

      if (!textarea || !analyzeBtn || !resultBox) return;

      const updateCount = () => {
        if (charCounter) {
          charCounter.textContent = textarea.value.length + " / 8,000";
        }
      };

      const setChannel = (value) => {
        selectedChannel = value || "auto";
        channelButtons.forEach((btn) => {
          const active = btn.getAttribute("data-channel") === selectedChannel;
          btn.classList.toggle("is-active", active);
          btn.setAttribute("aria-pressed", String(active));
        });
      };

      channelButtons.forEach((btn) => {
        btn.addEventListener("click", () => setChannel(btn.getAttribute("data-channel")));
      });

      sampleButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
          textarea.value = btn.getAttribute("data-sample-text") || "";
          setChannel(btn.getAttribute("data-sample-channel") || "auto");
          updateCount();
          hideError();
          textarea.focus();
        });
      });

      textarea.addEventListener("input", () => {
        updateCount();
        if (errorBox && !errorBox.hidden && textarea.value.trim().length >= 8) {
          hideError();
        }
      });

      function showError(message) {
        if (!errorBox) return;
        errorBox.textContent = message;
        errorBox.hidden = false;
      }

      function hideError() {
        if (!errorBox) return;
        errorBox.hidden = true;
        errorBox.textContent = "";
      }

      function setLoading(isLoading) {
        analyzeBtn.disabled = isLoading;
        if (clearBtn) clearBtn.disabled = isLoading;
        if (loadingBox) loadingBox.hidden = !isLoading;

        const label = analyzeBtn.querySelector("[data-btn-label]");
        const spinner = analyzeBtn.querySelector("[data-btn-spinner]");
        if (label) label.textContent = isLoading ? "Analyzing..." : "Analyze Message";
        if (spinner) spinner.hidden = !isLoading;
      }

      function renderResult(data) {
        const level = ["low", "medium", "high"].includes(data.risk_level) ? data.risk_level : "low";
        resultBox.innerHTML = "";
        resultBox.hidden = false;
        resultBox.classList.remove("is-visible");

        const top = el("div", "result-top");
        const badge = el("span", "risk-badge is-" + level);
        badge.appendChild(el("span", "risk-dot"));
        badge.appendChild(document.createTextNode(data.risk_label || "Assessment"));
        const scoreWrap = el("div", "result-score-wrap");
        scoreWrap.appendChild(el("span", "result-score-num", String(data.risk_score ?? 0)));
        scoreWrap.appendChild(el("span", "result-score-max", "/ 100 risk score"));
        top.appendChild(badge);
        top.appendChild(scoreWrap);

        const categoryTitle = el("h3", "result-category", data.category || "Risk Assessment");
        const channelMeta = el(
          "div",
          "result-channel-meta",
          "Analyzed as " + (data.channel_label || "message") + " \u00b7 " + (data.indicator_count || 0) + " indicator(s) flagged"
        );

        const meter = el("div", "risk-meter");
        const meterFill = el("div", "risk-meter-fill is-" + level);
        meter.appendChild(meterFill);

        const blocks = el("div", "result-blocks");

        const explBlock = el("div", "result-block");
        explBlock.appendChild(el("h4", "result-block-title", "Pattern Explanation"));
        explBlock.appendChild(el("p", "", data.explanation || ""));
        blocks.appendChild(explBlock);

        const indBlock = el("div", "result-block");
        indBlock.appendChild(el("h4", "result-block-title", "Risk Indicators"));
        if (Array.isArray(data.indicators) && data.indicators.length > 0) {
          const list = el("div", "indicator-list");
          data.indicators.forEach((item) => {
            const sev = ["low", "medium", "high"].includes(item.severity) ? item.severity : "low";
            const row = el("div", "indicator-item");
            row.appendChild(el("span", "indicator-sev-dot is-" + sev));
            const body = el("div");
            body.appendChild(el("div", "indicator-title", item.label || "Indicator"));
            if (item.detail) body.appendChild(el("div", "indicator-detail", item.detail));
            if (item.evidence) body.appendChild(el("code", "indicator-evidence", item.evidence));
            row.appendChild(body);
            list.appendChild(row);
          });
          indBlock.appendChild(list);
        } else {
          indBlock.appendChild(
            el(
              "p",
              "result-empty-note",
              "No suspicious keywords, impersonation cues, or risky URLs were triggered in this text."
            )
          );
        }
        blocks.appendChild(indBlock);

        const recBlock = el("div", "result-block");
        recBlock.appendChild(el("h4", "result-block-title", "Safety Recommendations"));
        const recList = el("ul", "rec-list");
        (data.recommendations || []).forEach((rec) => {
          const li = el("li");
          const iconWrap = el("span", "rec-check");
          iconWrap.appendChild(createCheckSvg());
          li.appendChild(iconWrap);
          li.appendChild(el("span", "", rec));
          recList.appendChild(li);
        });
        recBlock.appendChild(recList);
        blocks.appendChild(recBlock);

        const foot = el(
          "p",
          "result-footnote",
          data.saved_to_account
            ? "Saved to your CyberSafe analysis history."
            : "Sign in to save your scan history across devices. Always verify critical notices independently."
        );

        resultBox.appendChild(top);
        resultBox.appendChild(categoryTitle);
        resultBox.appendChild(channelMeta);
        resultBox.appendChild(meter);
        resultBox.appendChild(blocks);
        resultBox.appendChild(foot);

        requestAnimationFrame(() => {
          resultBox.classList.add("is-visible");
          setTimeout(() => {
            const pct = Math.max(4, Math.min(100, Number(data.risk_score) || 0));
            meterFill.style.width = pct + "%";
          }, 60);
        });

        resultBox.scrollIntoView({ behavior: prefersReduced ? "auto" : "smooth", block: "nearest" });
        if (Auth && data.saved_to_account) {
          Auth.saveStoredAnalysis(data);
        }
        prependHistoryRow(data);
      }

      function prependHistoryRow(data) {
        const historyList = document.querySelector("[data-analysis-history]");
        if (!historyList || !data.saved_to_account || !data.id) return;
        const emptyNote = document.querySelector("[data-history-empty]");
        if (emptyNote) emptyNote.remove();
        historyList.prepend(buildHistoryRow(data, true));
      }

      async function runAnalysis() {
        const text = textarea.value.trim();
        hideError();
        if (text.length < 8) {
          showError("Please paste at least 8 characters of the message you want to analyze.");
          textarea.focus();
          return;
        }
        if (text.length > 8000) {
          showError("Message is too long. Please limit input to 8,000 characters.");
          return;
        }

        resultBox.hidden = true;
        setLoading(true);
        try {
          const data = await API.analyzeMessage(text, selectedChannel);
          if (!data || typeof data !== "object") {
            showError("Unexpected response from analyzer API.");
            return;
          }
          renderResult(data);
        } catch (err) {
          showError(
            err.message ||
              "Network error while reaching the analyzer service. Please check your connection and try again."
          );
        } finally {
          setLoading(false);
        }
      }

      analyzeBtn.addEventListener("click", runAnalysis);
      if (clearBtn) {
        clearBtn.addEventListener("click", () => {
          textarea.value = "";
          updateCount();
          hideError();
          resultBox.hidden = true;
          resultBox.innerHTML = "";
          textarea.focus();
        });
      }

      updateCount();
    });
  }

  function buildHistoryRow(entry, allowDelete) {
    const level = ["low", "medium", "high"].includes(entry.risk_level) ? entry.risk_level : "low";
    const row = el("div", "history-row");
    row.setAttribute("data-history-id", String(entry.id));
    const main = el("div", "history-main");
    main.appendChild(el("div", "history-title", entry.category || "Risk Assessment"));
    main.appendChild(
      el(
        "div",
        "history-sub",
        (entry.message_preview || "") + (entry.created_at ? " \u00b7 " + entry.created_at : "")
      )
    );
    const right = el("div");
    right.style.display = "flex";
    right.style.alignItems = "center";
    right.style.gap = "8px";
    const label = entry.risk_label || (level.charAt(0).toUpperCase() + level.slice(1) + " Risk");
    right.appendChild(el("span", "risk-badge is-" + level, label + " \u00b7 " + entry.risk_score));
    if (allowDelete) {
      const delBtn = el("button", "btn btn-ghost btn-sm", "Remove");
      delBtn.type = "button";
      delBtn.setAttribute("data-delete-analysis", String(entry.id));
      right.appendChild(delBtn);
    }
    row.appendChild(main);
    row.appendChild(right);
    return row;
  }

  /* 6. Analysis History List & Delete */
  function initHistoryPanel() {
    const historyList = document.querySelector("[data-analysis-history]");
    if (historyList && Auth) {
      const user = Auth.getCurrentUser();
      const loginPrompt = document.querySelector("[data-history-login-prompt]");
      const desc = document.querySelector("[data-history-desc]");
      if (user) {
        if (loginPrompt) loginPrompt.hidden = true;
        if (desc) desc.textContent = "Saved securely to your account so you can review or remove them anytime.";
        const stored = Auth.getStoredAnalyses();
        if (stored.length > 0) {
          historyList.innerHTML = "";
          stored.forEach((entry) => historyList.appendChild(buildHistoryRow(entry, historyList.hasAttribute("data-allow-delete"))));
        }
      }
    }

    document.addEventListener("click", async (event) => {
      const btn = event.target.closest("[data-delete-analysis]");
      if (!btn) return;
      const id = btn.getAttribute("data-delete-analysis");
      if (!id) return;
      btn.disabled = true;
      try {
        await API.deleteAnalysis(id);
        if (Auth) Auth.removeStoredAnalysis(id);
        const row = btn.closest("[data-history-id]");
        if (row) row.remove();
      } catch (_err) {
        btn.disabled = false;
        showFlash("error", "Unable to remove that analysis right now. Please check your backend connection.");
      }
    });
  }

  /* 7. Learning Module Completion Badges & Progress */
  function syncModuleStatusUI() {
    const completedSet = new Set(Auth ? Auth.getCompletedModules() : []);
    const total = DATA.learningModules.length || 3;
    const doneCount = DATA.learningModules.filter((m) => completedSet.has(m.slug)).length;
    const pct = total ? Math.round((doneCount / total) * 100) : 0;

    document.querySelectorAll("[data-module-card]").forEach((card) => {
      const slug = card.getAttribute("data-module-card");
      const done = completedSet.has(slug);
      const pill = card.querySelector("[data-module-pill]");
      const ctaLabel = card.querySelector("[data-module-cta-label]");
      if (pill) {
        const mins = pill.getAttribute("data-reading-minutes") || "4";
        pill.className = "status-pill " + (done ? "is-done" : "is-pending");
        pill.textContent = done ? "Completed" : mins + " min read";
      }
      if (ctaLabel) {
        ctaLabel.textContent = done ? "Review Lesson" : "Start Learning";
      }
    });

    document.querySelectorAll("[data-progress-label]").forEach((node) => {
      node.textContent = doneCount + " / " + total + " completed";
    });
    document.querySelectorAll("[data-progress-count]").forEach((node) => {
      node.textContent = doneCount + " / " + total;
    });
    document.querySelectorAll("[data-progress-pct-label]").forEach((node) => {
      node.textContent = "Modules Completed (" + pct + "%)";
    });
    document.querySelectorAll("[data-progress-bar]").forEach((bar) => {
      bar.style.width = pct + "%";
    });
  }

  /* 8. Learning Detail Page Renderer */
  function initLearningDetailPage() {
    const container = document.querySelector("[data-learning-detail]");
    if (!container) return;

    const params = new URLSearchParams(window.location.search);
    const requestedSlug = params.get("slug") || "phishing-awareness";
    const modules = DATA.learningModules || [];
    const idx = Math.max(0, modules.findIndex((m) => m.slug === requestedSlug));
    const mod = modules[idx];
    if (!mod) return;

    document.title = mod.title + " \u2014 CyberSafe Learning";
    const prevMod = idx > 0 ? modules[idx - 1] : null;
    const nextMod = idx < modules.length - 1 ? modules[idx + 1] : null;

    const setText = (sel, text) => {
      const node = container.querySelector(sel);
      if (node) node.textContent = text;
    };

    setText("[data-lesson-title]", mod.title);
    setText("[data-lesson-subtitle]", mod.subtitle);
    setText("[data-lesson-overview]", mod.overview);

    const conceptsWrap = container.querySelector("[data-lesson-concepts]");
    if (conceptsWrap) {
      conceptsWrap.innerHTML = "";
      (mod.key_concepts || []).forEach((c) => {
        const tile = el("div", "concept-tile");
        tile.appendChild(el("h3", "", c.title));
        tile.appendChild(el("p", "", c.body));
        conceptsWrap.appendChild(tile);
      });
    }

    const flagsWrap = container.querySelector("[data-lesson-flags]");
    if (flagsWrap) {
      flagsWrap.innerHTML = "";
      (mod.red_flags || []).forEach((flag) => {
        const li = el("li");
        const dot = el("span", "list-bullet-dot list-bullet-warn");
        dot.setAttribute("aria-hidden", "true");
        li.appendChild(dot);
        li.appendChild(el("span", "", flag));
        flagsWrap.appendChild(li);
      });
    }

    const exampleBox = container.querySelector("[data-lesson-example]");
    if (exampleBox && mod.real_world_example) {
      setText("[data-example-label]", mod.real_world_example.label);
      setText("[data-example-quote]", mod.real_world_example.message);
      const annWrap = exampleBox.querySelector("[data-example-annotations]");
      if (annWrap) {
        annWrap.innerHTML = "";
        (mod.real_world_example.annotations || []).forEach((note) => {
          const li = el("li");
          const dot = el("span", "list-bullet-dot");
          dot.setAttribute("aria-hidden", "true");
          li.appendChild(dot);
          li.appendChild(el("span", "", note));
          annWrap.appendChild(li);
        });
      }
      exampleBox.hidden = false;
    }

    const stepsWrap = container.querySelector("[data-lesson-steps]");
    if (stepsWrap) {
      stepsWrap.innerHTML = "";
      (mod.protective_steps || []).forEach((step) => {
        const li = el("li");
        const dot = el("span", "list-bullet-dot");
        dot.setAttribute("aria-hidden", "true");
        li.appendChild(dot);
        li.appendChild(el("span", "", step));
        stepsWrap.appendChild(li);
      });
    }

    const checkBox = container.querySelector("[data-lesson-check]");
    if (checkBox && mod.quick_check) {
      setText("[data-check-question]", mod.quick_check.question);
      setText("[data-check-answer]", mod.quick_check.answer);
      checkBox.hidden = false;
    }

    const navRight = container.querySelector("[data-lesson-nav-right]");
    if (navRight) {
      navRight.innerHTML = "";
      if (prevMod) {
        const prevLink = el("a", "btn btn-ghost btn-sm", "Previous Topic");
        prevLink.href = "learning-detail.html?slug=" + encodeURIComponent(prevMod.slug);
        navRight.appendChild(prevLink);
      }
      const nextLink = el("a", "btn btn-primary btn-sm");
      if (nextMod) {
        nextLink.href = "learning-detail.html?slug=" + encodeURIComponent(nextMod.slug);
        nextLink.appendChild(el("span", "", "Next: " + nextMod.title));
      } else {
        nextLink.href = "quiz.html";
        nextLink.appendChild(el("span", "", "Proceed to Quiz"));
      }
      nextLink.appendChild(createArrowSvg(14, 1.5));
      navRight.appendChild(nextLink);
    }

    const pill = container.querySelector("[data-lesson-pill]");
    const completeBtn = container.querySelector("[data-complete-toggle]");
    function updateLessonStatus() {
      const done = new Set(Auth ? Auth.getCompletedModules() : []).has(mod.slug);
      if (pill) {
        pill.className = "status-pill " + (done ? "is-done" : "is-pending");
        pill.textContent = done
          ? "Completed"
          : "Module 0" + (idx + 1) + " \u00b7 " + mod.reading_minutes + " min read";
      }
      if (completeBtn) {
        completeBtn.className = "btn " + (done ? "btn-secondary" : "btn-accent");
        completeBtn.textContent = done ? "Completed \u2014 Mark Incomplete" : "Mark Module as Complete";
      }
    }

    if (completeBtn) {
      completeBtn.addEventListener("click", async () => {
        completeBtn.disabled = true;
        let isCompleted;
        try {
          const res = await API.toggleLearningComplete(mod.slug);
          if (res && typeof res === "object" && typeof res.completed === "boolean") {
            isCompleted = res.completed;
            const set = new Set(Auth.getCompletedModules());
            if (isCompleted) set.add(mod.slug);
            else set.delete(mod.slug);
            Auth.setCompletedModules(Array.from(set));
          } else {
            isCompleted = Auth.toggleLocalModuleComplete(mod.slug).completed;
          }
        } catch (_err) {
          isCompleted = Auth.toggleLocalModuleComplete(mod.slug).completed;
        } finally {
          completeBtn.disabled = false;
        }
        updateLessonStatus();
        showFlash(
          isCompleted ? "success" : "info",
          isCompleted
            ? "Marked '" + mod.title + "' as completed."
            : "Marked '" + mod.title + "' as incomplete."
        );
      });
    }

    updateLessonStatus();
  }

  /* 9. Minimal Step-by-Step Quiz Controller */
  function initQuizPage() {
    const quizForm = document.querySelector("[data-quiz-form]");
    if (!quizForm) return;

    const cardsWrap = quizForm.querySelector("[data-quiz-cards]");
    const questions = DATA.quizQuestions || [];
    if (cardsWrap && cardsWrap.children.length === 0 && questions.length > 0) {
      questions.forEach((q, idx) => {
        const card = el("div", "quiz-question-card" + (idx === 0 ? " is-active" : ""));
        card.setAttribute("data-quiz-card", String(q.id));
        const pill = el("span", "eyebrow-pill", q.topic_label);
        pill.style.marginBottom = "10px";
        card.appendChild(pill);
        card.appendChild(el("h2", "quiz-question-text", q.prompt));
        const optsWrap = el("div", "quiz-options");
        q.options.forEach((optionText, optIdx) => {
          const label = el("label", "quiz-option");
          const radio = document.createElement("input");
          radio.type = "radio";
          radio.name = "question_" + q.id;
          radio.value = String(optIdx);
          const radioUi = el("span", "quiz-radio-ui");
          radioUi.setAttribute("aria-hidden", "true");
          label.appendChild(radio);
          label.appendChild(radioUi);
          label.appendChild(el("span", "quiz-option-text", optionText));
          optsWrap.appendChild(label);
        });
        card.appendChild(optsWrap);
        cardsWrap.appendChild(card);
      });
    }

    const cards = Array.from(quizForm.querySelectorAll("[data-quiz-card]"));
    const progressFill = quizForm.querySelector("[data-quiz-progress]");
    const stepLabel = quizForm.querySelector("[data-quiz-step-label]");
    const prevBtn = quizForm.querySelector("[data-quiz-prev]");
    const nextBtn = quizForm.querySelector("[data-quiz-next]");
    const submitBtn = quizForm.querySelector("[data-quiz-submit]");
    const errorBox = quizForm.querySelector("[data-quiz-error]");
    const total = cards.length;
    let current = 0;

    function showCard(index) {
      current = Math.max(0, Math.min(total - 1, index));
      cards.forEach((card, i) => card.classList.toggle("is-active", i === current));
      if (stepLabel) stepLabel.textContent = "Question " + (current + 1) + " of " + total;
      if (progressFill && total > 0) progressFill.style.width = ((current + 1) / total) * 100 + "%";
      if (prevBtn) prevBtn.disabled = current === 0;
      if (nextBtn) nextBtn.hidden = current === total - 1;
      if (submitBtn) submitBtn.hidden = current !== total - 1;
      if (errorBox) errorBox.hidden = true;
    }

    function currentHasSelection() {
      const card = cards[current];
      return Boolean(card && card.querySelector('input[type="radio"]:checked'));
    }

    quizForm.querySelectorAll(".quiz-option").forEach((label) => {
      const radio = label.querySelector('input[type="radio"]');
      if (!radio) return;
      radio.addEventListener("change", () => {
        const group = label.closest(".quiz-options");
        if (group) {
          group.querySelectorAll(".quiz-option").forEach((opt) => opt.classList.remove("is-selected"));
        }
        label.classList.add("is-selected");
        if (errorBox) errorBox.hidden = true;
      });
    });

    if (prevBtn) prevBtn.addEventListener("click", () => showCard(current - 1));

    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        if (!currentHasSelection()) {
          if (errorBox) {
            errorBox.textContent = "Please choose an answer to continue.";
            errorBox.hidden = false;
          }
          return;
        }
        showCard(current + 1);
      });
    }

    quizForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!currentHasSelection()) {
        if (errorBox) {
          errorBox.textContent = "Please select an answer for the final question before submitting.";
          errorBox.hidden = false;
        }
        return;
      }

      const answers = {};
      cards.forEach((card) => {
        const qId = card.getAttribute("data-quiz-card");
        const checked = card.querySelector('input[type="radio"]:checked');
        if (qId && checked) answers[qId] = Number(checked.value);
      });

      if (Object.keys(answers).length < total) {
        const missing = total - Object.keys(answers).length;
        if (errorBox) {
          errorBox.textContent = "Please answer all questions before submitting (" + missing + " remaining).";
          errorBox.hidden = false;
        }
        return;
      }

      if (submitBtn) submitBtn.disabled = true;
      try {
        const res = await API.submitQuiz(answers);
        if (res && typeof res === "object" && res.attempt_id) {
          if (Auth) Auth.setLastQuizAttempt(res);
          window.location.href = "quiz-result.html?attempt=" + encodeURIComponent(res.attempt_id);
        } else if (res && res.redirect_url) {
          window.location.href = res.redirect_url;
        } else {
          if (errorBox) {
            errorBox.textContent = "Quiz scoring requires a JSON backend response from /quiz/submit/.";
            errorBox.hidden = false;
          }
        }
      } catch (err) {
        if (errorBox) {
          errorBox.textContent =
            err.message ||
            "Unable to submit quiz to the backend scoring service. Ensure your backend API is running and configured in js/api.js.";
          errorBox.hidden = false;
        }
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });

    if (total > 0) showCard(0);
  }

  /* 10. Quiz Result & Certificate Page */
  function initQuizResultPage() {
    const root = document.querySelector("[data-quiz-result]");
    if (!root) return;

    const params = new URLSearchParams(window.location.search);
    const attemptId = params.get("attempt");
    const attempt = Auth ? Auth.getLastQuizAttempt() : null;
    const certForm = root.querySelector("[data-cert-form]");
    const emptyState = root.querySelector("[data-result-empty]");
    const contentState = root.querySelector("[data-result-content]");

    if (!attempt || (attemptId && String(attempt.attempt_id || attempt.id) !== attemptId)) {
      if (emptyState) emptyState.hidden = false;
      if (contentState) contentState.hidden = true;
      return;
    }

    if (emptyState) emptyState.hidden = true;
    if (contentState) contentState.hidden = false;

    const passed = Boolean(attempt.passed);
    const badge = root.querySelector("[data-result-badge]");
    const heading = root.querySelector("[data-result-heading]");
    const lead = root.querySelector("[data-result-lead]");
    if (badge) {
      badge.className = "risk-badge " + (passed ? "is-low" : "is-medium");
      badge.innerHTML = "";
      badge.appendChild(el("span", "risk-dot"));
      badge.appendChild(
        document.createTextNode(
          passed ? "Passed \u00b7 Certificate Eligible" : "Score Below " + DATA.passPercentage + "%"
        )
      );
    }
    if (heading) {
      heading.innerHTML = "";
      heading.appendChild(document.createTextNode(passed ? "Well Done. " : "Almost There. "));
      heading.appendChild(el("span", "text-muted-tone", passed ? "You Passed." : "Review & Retry."));
    }
    if (lead) {
      lead.textContent = passed
        ? "You scored " + attempt.percentage + "% on the CyberSafe awareness assessment, demonstrating strong recognition of everyday digital threats."
        : "You scored " + attempt.percentage + "%. Review the explanations below, revisit any learning topic, and retake the quiz to reach " + DATA.passPercentage + "%.";
    }

    const scorePct = root.querySelector("[data-result-pct]");
    const scoreRaw = root.querySelector("[data-result-raw]");
    if (scorePct) scorePct.textContent = (attempt.percentage ?? 0) + "%";
    if (scoreRaw) scoreRaw.textContent = (attempt.score ?? 0) + " / " + (attempt.total_questions ?? 12);

    const certSection = root.querySelector("[data-certificate-section]");
    const certIssued = root.querySelector("[data-certificate-issued]");
    if (certSection) certSection.hidden = !passed;

    if (passed && attempt.certificate && certIssued && certForm) {
      certForm.hidden = true;
      certIssued.hidden = false;
      const cert = attempt.certificate;
      const nameNode = certIssued.querySelector("[data-cert-name]");
      const metaNode = certIssued.querySelector("[data-cert-meta]");
      const dlLink = certIssued.querySelector("[data-cert-download]");
      const verifyLink = certIssued.querySelector("[data-cert-verify]");
      if (nameNode) nameNode.textContent = cert.recipient_name || "Learner";
      if (metaNode) metaNode.textContent = "ID: " + cert.certificate_code + " \u00b7 Issued " + (cert.issued_date || "");
      if (dlLink) dlLink.href = API.getCertificateDownloadUrl(cert.id);
      if (verifyLink) verifyLink.href = "certificate-verify.html?code=" + encodeURIComponent(cert.certificate_code);
    }

    if (certForm) {
      const errorNode = certForm.querySelector("[data-cert-error]");
      certForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        if (errorNode) errorNode.hidden = true;
        const recipientName = (certForm.recipient_name.value || "").trim();
        if (recipientName.length < 2) {
          if (errorNode) {
            errorNode.textContent = "Please enter your full name (at least 2 characters).";
            errorNode.hidden = false;
          }
          return;
        }
        try {
          const issued = await API.issueCertificate(attempt.attempt_id || attempt.id, recipientName);
          if (issued && issued.certificate) {
            attempt.certificate = issued.certificate;
            Auth.setLastQuizAttempt(attempt);
            window.location.reload();
          }
        } catch (err) {
          if (errorNode) {
            errorNode.textContent = err.message || "Unable to issue certificate. Please check backend connectivity.";
            errorNode.hidden = false;
          }
        }
      });
    }

    const reviewList = document.querySelector("[data-review-list]");
    if (reviewList && Array.isArray(attempt.review_items)) {
      reviewList.innerHTML = "";
      attempt.review_items.forEach((item) => {
        const card = el("article", "review-item reveal is-visible");
        const head = el("div", "review-head");
        head.appendChild(el("span", "eyebrow-pill", item.topic_label));
        const badgeNode = el("span", "risk-badge " + (item.is_correct ? "is-low" : "is-high"), item.is_correct ? "Correct" : "Incorrect");
        badgeNode.style.padding = "4px 11px";
        badgeNode.style.fontSize = "0.75rem";
        head.appendChild(badgeNode);
        card.appendChild(head);
        card.appendChild(el("h3", "review-prompt", item.order + ". " + item.prompt));
        const meta = el("div", "review-meta");
        const yours = el("div");
        yours.appendChild(document.createTextNode("Your answer: "));
        yours.appendChild(el("strong", "", item.selected_text));
        yours.lastChild.style.color = "var(--ink)";
        meta.appendChild(yours);
        if (!item.is_correct) {
          const corr = el("div");
          corr.style.marginTop = "2px";
          corr.appendChild(document.createTextNode("Correct answer: "));
          const strong = el("strong", "", item.correct_text);
          strong.style.color = "var(--accent)";
          corr.appendChild(strong);
          meta.appendChild(corr);
        }
        const expl = el("p", "", item.explanation);
        expl.style.margin = "8px 0 0";
        expl.style.color = "var(--ink-soft)";
        meta.appendChild(expl);
        card.appendChild(meta);
        reviewList.appendChild(card);
      });
    }
  }

  /* 11. Certificate Verification Page */
  async function initVerifyPage() {
    const root = document.querySelector("[data-verify-root]");
    if (!root) return;
    const params = new URLSearchParams(window.location.search);
    const code = (params.get("code") || "").trim();
    const form = root.querySelector("[data-verify-form]");
    const result = root.querySelector("[data-verify-result]");

    if (form) {
      form.addEventListener("submit", (event) => {
        event.preventDefault();
        const inputVal = (form.code.value || "").trim();
        if (!inputVal) return;
        window.location.href = "certificate-verify.html?code=" + encodeURIComponent(inputVal);
      });
    }

    if (!code || !result) return;
    if (form && form.code) form.code.value = code;

    try {
      const data = await API.verifyCertificate(code);
      result.hidden = false;
      result.innerHTML = "";
      if (data && typeof data === "object" && data.certificate_code) {
        const badge = el("span", "risk-badge is-low");
        badge.appendChild(el("span", "risk-dot"));
        badge.appendChild(document.createTextNode("Verified Authentic Certificate"));
        result.appendChild(badge);
        const h1 = el("h1", "page-title", data.recipient_name);
        h1.style.marginTop = "18px";
        h1.style.fontSize = "clamp(1.85rem,3.6vw,2.6rem)";
        result.appendChild(h1);
        const p = el("p", "lead-copy", data.course_title);
        p.style.marginTop = "12px";
        result.appendChild(p);
        const grid = el("div", "result-summary-grid");
        grid.style.width = "100%";
        grid.style.maxWidth = "600px";
        [
          [data.certificate_code, "Certificate ID"],
          [data.score_percentage + "%", "Score Achieved"],
          [data.issued_date || "", "Issue Date"],
        ].forEach(([val, lbl]) => {
          const tile = el("div", "summary-tile");
          const v = el("div", "summary-tile-value", String(val));
          v.style.fontSize = "1.25rem";
          tile.appendChild(v);
          tile.appendChild(el("div", "summary-tile-label", lbl));
          grid.appendChild(tile);
        });
        result.appendChild(grid);
        if (data.id) {
          const wrap = el("div");
          wrap.style.marginTop = "28px";
          const dl = el("a", "btn btn-primary", "Download PDF Copy");
          dl.href = API.getCertificateDownloadUrl(data.id);
          wrap.appendChild(dl);
          result.appendChild(wrap);
        }
      } else {
        throw new Error("Certificate not found");
      }
    } catch (_err) {
      result.hidden = false;
      result.innerHTML = "";
      const badge = el("span", "risk-badge is-high");
      badge.appendChild(el("span", "risk-dot"));
      badge.appendChild(document.createTextNode("Certificate Not Found"));
      result.appendChild(badge);
      const h1 = el("h1", "page-title", 'No Match for \u201c' + code + '\u201d');
      h1.style.marginTop = "18px";
      h1.style.fontSize = "clamp(1.75rem,3.4vw,2.4rem)";
      result.appendChild(h1);
      const p = el(
        "p",
        "lead-copy",
        "Please double-check the certificate verification code printed on the bottom-right corner of the PDF certificate, or verify that the backend API is connected."
      );
      p.style.marginTop = "12px";
      result.appendChild(p);
    }
  }

  /* 12. Dashboard Page */
  function initDashboardPage() {
    const root = document.querySelector("[data-dashboard-root]");
    if (!root || !Auth) return;
    const user = Auth.getCurrentUser();
    const greeting = root.querySelector("[data-dashboard-greeting]");
    const signInBanner = root.querySelector("[data-dashboard-signin]");
    if (user) {
      if (greeting) greeting.textContent = "Hello, " + Auth.getDisplayName(user) + ".";
      if (signInBanner) signInBanner.hidden = true;
    } else {
      if (greeting) greeting.textContent = "Your Safety Dashboard.";
      if (signInBanner) signInBanner.hidden = false;
    }

    const modList = root.querySelector("[data-dashboard-modules]");
    if (modList) {
      const completed = new Set(Auth.getCompletedModules());
      modList.innerHTML = "";
      DATA.learningModules.forEach((mod) => {
        const done = completed.has(mod.slug);
        const row = el("div", "history-row");
        const main = el("div", "history-main");
        main.appendChild(el("div", "history-title", mod.title));
        main.appendChild(el("div", "history-sub", mod.reading_minutes + " min read"));
        const right = el("div");
        right.style.display = "flex";
        right.style.alignItems = "center";
        right.style.gap = "10px";
        right.appendChild(el("span", "status-pill " + (done ? "is-done" : "is-pending"), done ? "Completed" : "In progress"));
        const open = el("a", "btn btn-secondary btn-sm", "Open");
        open.href = "learning-detail.html?slug=" + encodeURIComponent(mod.slug);
        right.appendChild(open);
        row.appendChild(main);
        row.appendChild(right);
        modList.appendChild(row);
      });
    }

    const analysesCount = root.querySelector("[data-analyses-count]");
    if (analysesCount) {
      analysesCount.textContent = String(Auth.getStoredAnalyses().length);
    }
  }

  /* 13. Contact Form */
  function initContactForm() {
    const form = document.querySelector("[data-contact-form]");
    if (!form) return;
    const successCard = document.querySelector("[data-contact-success]");
    const errorBox = form.querySelector("[data-form-error]");
    const submitBtn = form.querySelector('button[type="submit"]');

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (errorBox) errorBox.hidden = true;
      form.querySelectorAll("[data-field-error]").forEach((e) => {
        e.textContent = "";
        e.hidden = true;
      });

      const name = (form.name.value || "").trim();
      const email = (form.email.value || "").trim();
      const subject = (form.subject.value || "").trim();
      const message = (form.message.value || "").trim();
      let valid = true;

      const setErr = (k, msg) => {
        const elErr = form.querySelector(`[data-field-error="${k}"]`);
        if (elErr) {
          elErr.textContent = msg;
          elErr.hidden = false;
        }
        valid = false;
      };

      if (!name) setErr("name", "This field is required.");
      if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) setErr("email", "Enter a valid email address.");
      if (!subject) setErr("subject", "This field is required.");
      if (message.length < 10) setErr("message", "Please enter at least 10 characters.");
      if (!valid) return;

      if (submitBtn) submitBtn.disabled = true;
      try {
        await API.submitContact({ name, email, subject, message });
        form.reset();
        if (successCard) successCard.hidden = false;
        showFlash("success", "Thank you \u2014 your message has been received.");
      } catch (err) {
        if (errorBox) {
          errorBox.textContent = err.message || "Unable to send message. Please check backend connectivity and try again.";
          errorBox.hidden = false;
        }
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initHeader();
    consumePendingFlash();
    initFlashDismiss();
    initAnalyzers();
    initHistoryPanel();
    syncModuleStatusUI();
    initLearningDetailPage();
    initQuizPage();
    initQuizResultPage();
    initVerifyPage();
    initDashboardPage();
    initContactForm();
    if (Auth) {
      Auth.initLoginForm();
      Auth.initRegisterForm();
    }
    observeReveals(document);
  });
})(window);
