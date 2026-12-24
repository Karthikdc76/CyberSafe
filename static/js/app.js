/* CyberSafe Interactive Frontend Script
   Clean vanilla JS with strict DOM text escaping (no unsafe HTML injection).
*/
(function () {
  "use strict";

  function getCookie(name) {
    const cookieStr = document.cookie || "";
    const parts = cookieStr.split(";");
    for (let i = 0; i < parts.length; i += 1) {
      const part = parts[i].trim();
      if (part.startsWith(name + "=")) {
        return decodeURIComponent(part.slice(name.length + 1));
      }
    }
    return "";
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (typeof text === "string") node.textContent = text;
    return node;
  }

  /* 1. Sticky Navbar Scrolled State */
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

  /* 3. Scroll Reveal Observer */
  const revealNodes = document.querySelectorAll(".reveal");
  const prefersReduced =
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (prefersReduced || !("IntersectionObserver" in window)) {
    revealNodes.forEach((node) => node.classList.add("is-visible"));
  } else {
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
    revealNodes.forEach((node) => observer.observe(node));
  }

  /* 4. Flash Banner Dismiss */
  document.querySelectorAll("[data-flash-close]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const banner = btn.closest(".flash-banner");
      if (banner) banner.remove();
    });
  });

  /* 5. AI Scam Message Analyzer Widget */
  document.querySelectorAll("[data-analyzer]").forEach((root) => {
    const textarea = root.querySelector("[data-analyzer-input]");
    const charCounter = root.querySelector("[data-char-count]");
    const analyzeBtn = root.querySelector("[data-analyze-btn]");
    const clearBtn = root.querySelector("[data-clear-btn]");
    const errorBox = root.querySelector("[data-analyzer-error]");
    const loadingBox = root.querySelector("[data-analyzer-loading]");
    const resultBox = root.querySelector("[data-analyzer-result]");
    const endpoint = root.getAttribute("data-endpoint") || "/api/analyze/";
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
        const ch = btn.getAttribute("data-sample-channel") || "auto";
        setChannel(ch);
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

    function renderResult(data) {
      const level = ["low", "medium", "high"].includes(data.risk_level) ? data.risk_level : "low";
      resultBox.innerHTML = "";
      resultBox.hidden = false;
      resultBox.classList.remove("is-visible");

      // Top row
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
        "Analyzed as " + (data.channel_label || "message") + " · " + (data.indicator_count || 0) + " indicator(s) flagged"
      );

      const meter = el("div", "risk-meter");
      const meterFill = el("div", "risk-meter-fill is-" + level);
      meter.appendChild(meterFill);

      const blocks = el("div", "result-blocks");

      // Explanation block
      const explBlock = el("div", "result-block");
      explBlock.appendChild(el("h4", "result-block-title", "Pattern Explanation"));
      explBlock.appendChild(el("p", "", data.explanation || ""));
      blocks.appendChild(explBlock);

      // Risk indicators block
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

      // Safety recommendations block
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
      prependHistoryRow(data);
    }

    function prependHistoryRow(data) {
      const historyList = document.querySelector("[data-analysis-history]");
      if (!historyList || !data.saved_to_account || !data.id) return;
      const emptyNote = document.querySelector("[data-history-empty]");
      if (emptyNote) emptyNote.remove();

      const row = el("div", "history-row");
      row.setAttribute("data-history-id", String(data.id));
      const main = el("div", "history-main");
      main.appendChild(el("div", "history-title", data.category || "Risk Assessment"));
      main.appendChild(
        el("div", "history-sub", (data.message_preview || "") + " · " + (data.created_at || "Just now"))
      );
      const right = el("div");
      right.style.display = "flex";
      right.style.alignItems = "center";
      right.style.gap = "8px";
      const badge = el("span", "risk-badge is-" + data.risk_level, data.risk_label + " · " + data.risk_score);
      const delBtn = el("button", "btn btn-ghost btn-sm", "Remove");
      delBtn.type = "button";
      delBtn.setAttribute("data-delete-analysis", String(data.id));
      right.appendChild(badge);
      right.appendChild(delBtn);
      row.appendChild(main);
      row.appendChild(right);
      historyList.prepend(row);
    }

    async function runAnalysis() {
      const text = textarea.value.trim();
      hideError();
      if (text.length < 8) {
        showError("Please paste at least 8 characters of the message you want to analyze.");
        textarea.focus();
        return;
      }

      resultBox.hidden = true;
      setLoading(true);
      try {
        const res = await fetch(endpoint, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCookie("csrftoken"),
          },
          body: JSON.stringify({ message: text, channel: selectedChannel }),
        });
        const data = await res.json();
        if (!res.ok) {
          showError(data.error || "Unable to analyze this message right now. Please try again.");
          return;
        }
        renderResult(data);
      } catch (_err) {
        showError("Network error while reaching the analyzer service. Please check your connection and try again.");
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

  /* 6. Delete Analysis History Entry */
  document.addEventListener("click", async (event) => {
    const btn = event.target.closest("[data-delete-analysis]");
    if (!btn) return;
    const id = btn.getAttribute("data-delete-analysis");
    if (!id) return;
    btn.disabled = true;
    try {
      const res = await fetch("/api/analyses/" + encodeURIComponent(id) + "/", {
        method: "DELETE",
        headers: { "X-CSRFToken": getCookie("csrftoken") },
      });
      if (res.ok) {
        const row = btn.closest("[data-history-id]");
        if (row) row.remove();
      } else {
        btn.disabled = false;
      }
    } catch (_err) {
      btn.disabled = false;
    }
  });

  /* 7. Minimal Step-by-Step Quiz Controller */
  const quizForm = document.querySelector("[data-quiz-form]");
  if (quizForm) {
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
      cards.forEach((card, i) => {
        card.classList.toggle("is-active", i === current);
      });
      if (stepLabel) stepLabel.textContent = "Question " + (current + 1) + " of " + total;
      if (progressFill) progressFill.style.width = ((current + 1) / total) * 100 + "%";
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

    if (prevBtn) {
      prevBtn.addEventListener("click", () => showCard(current - 1));
    }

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

    quizForm.addEventListener("submit", (event) => {
      if (!currentHasSelection()) {
        event.preventDefault();
        if (errorBox) {
          errorBox.textContent = "Please select an answer for the final question before submitting.";
          errorBox.hidden = false;
        }
      }
    });

    if (total > 0) showCard(0);
  }
})();
