/* ===================================================
   CareerHub — Enhanced JavaScript v2
   10 Dynamic Features + Mobile + Animations
   =================================================== */

// ─── Theme Toggle (Feature 1 partial) ──────────────
(function () {
  var t = localStorage.getItem('careerhub-theme') || 'dark';
  document.documentElement.setAttribute('data-theme', t);
})();

document.addEventListener('DOMContentLoaded', () => {

  // ═══════════════════════════════════════════════════
  // FEATURE 1: Light / Dark Theme Toggle
  // ═══════════════════════════════════════════════════
  const htmlEl = document.documentElement;
  const toggleBtn = document.getElementById('theme-toggle');
  const themeIcon = toggleBtn ? toggleBtn.querySelector('.theme-icon') : null;

  function applyThemeIcon() {
    if (!themeIcon) return;
    themeIcon.textContent = htmlEl.getAttribute('data-theme') === 'light' ? '☀️' : '🌙';
  }
  applyThemeIcon();

  if (toggleBtn) {
    toggleBtn.addEventListener('click', () => {
      const next = htmlEl.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      if (themeIcon) {
        themeIcon.style.transform = 'rotate(360deg) scale(1.3)';
        setTimeout(() => {
          htmlEl.setAttribute('data-theme', next);
          localStorage.setItem('careerhub-theme', next);
          applyThemeIcon();
          themeIcon.style.transform = '';
        }, 200);
      } else {
        htmlEl.setAttribute('data-theme', next);
        localStorage.setItem('careerhub-theme', next);
      }
    });
  }

  // ═══════════════════════════════════════════════════
  // FEATURE 2: Mobile Hamburger Menu
  // ═══════════════════════════════════════════════════
  const hamburger = document.getElementById('hamburger');
  const mobileMenu = document.getElementById('mobile-menu');

  if (hamburger && mobileMenu) {
    hamburger.addEventListener('click', (e) => {
      e.stopPropagation();
      const isOpen = mobileMenu.classList.toggle('open');
      hamburger.classList.toggle('open', isOpen);
      hamburger.setAttribute('aria-expanded', isOpen);
      document.body.style.overflow = isOpen ? 'hidden' : '';
    });

    // Close on outside click
    document.addEventListener('click', (e) => {
      if (!hamburger.contains(e.target) && !mobileMenu.contains(e.target)) {
        mobileMenu.classList.remove('open');
        hamburger.classList.remove('open');
        hamburger.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      }
    });

    // Close on link click
    mobileMenu.querySelectorAll('.mobile-link').forEach(link => {
      link.addEventListener('click', () => {
        mobileMenu.classList.remove('open');
        hamburger.classList.remove('open');
        document.body.style.overflow = '';
      });
    });
  }

  // ═══════════════════════════════════════════════════
  // FEATURE 3: Live AJAX Job Search
  // ═══════════════════════════════════════════════════
  const heroSearchInput = document.getElementById('hero-search-input');
  const searchDropdown = document.getElementById('search-dropdown');
  let searchTimeout = null;

  if (heroSearchInput && searchDropdown) {
    heroSearchInput.addEventListener('input', () => {
      const q = heroSearchInput.value.trim();
      clearTimeout(searchTimeout);

      if (q.length < 2) {
        searchDropdown.classList.remove('active');
        searchDropdown.innerHTML = '';
        return;
      }

      searchTimeout = setTimeout(async () => {
        try {
          const res = await fetch(`/jobs/search/?q=${encodeURIComponent(q)}`);
          const data = await res.json();

          if (data.results.length === 0) {
            searchDropdown.innerHTML = '<div style="padding:16px;text-align:center;color:var(--text-muted);font-size:.85rem;">No jobs found for "' + escapeHtml(q) + '"</div>';
          } else {
            searchDropdown.innerHTML = data.results.map(job => `
              <a href="${job.url}" class="search-result-item">
                <div style="width:36px;height:36px;border-radius:8px;background:linear-gradient(135deg,var(--primary),var(--secondary));display:flex;align-items:center;justify-content:center;font-size:.85rem;font-weight:700;color:white;flex-shrink:0;">
                  ${escapeHtml(job.company[0].toUpperCase())}
                </div>
                <div style="flex:1;min-width:0;">
                  <div style="font-weight:600;font-size:.85rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${escapeHtml(job.title)}</div>
                  <div style="font-size:.75rem;color:var(--text-muted);">${escapeHtml(job.company)} · ${escapeHtml(job.location)}</div>
                </div>
                <span class="badge badge-primary" style="flex-shrink:0;">${escapeHtml(job.type)}</span>
              </a>
            `).join('') + `<div style="padding:10px 16px;border-top:1px solid var(--border);font-size:.78rem;color:var(--text-muted);text-align:center;"><a href="/jobs/?q=${encodeURIComponent(q)}" style="color:var(--primary);">See all ${data.count} results →</a></div>`;
          }
          searchDropdown.classList.add('active');
        } catch (err) {
          console.error('Search failed', err);
        }
      }, 280);
    });

    // Close dropdown on outside click
    document.addEventListener('click', (e) => {
      if (!heroSearchInput.closest('.search-hero-wrap').contains(e.target)) {
        searchDropdown.classList.remove('active');
      }
    });

    heroSearchInput.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') searchDropdown.classList.remove('active');
      if (e.key === 'Enter') {
        e.preventDefault();
        window.location.href = `/jobs/?q=${encodeURIComponent(heroSearchInput.value)}`;
      }
    });
  }

  // ═══════════════════════════════════════════════════
  // FEATURE 4: Typewriter Hero Animation
  // ═══════════════════════════════════════════════════
  const typeTarget = document.getElementById('typewriter-target');
  const typeWords = ['Dream Job', 'Perfect Career', 'Next Opportunity', 'Future Role', 'Ideal Company'];
  let typeIdx = 0, typeCharIdx = 0, typeDeleting = false;

  function typeWrite() {
    if (!typeTarget) return;
    const current = typeWords[typeIdx];
    if (typeDeleting) {
      typeTarget.textContent = current.slice(0, --typeCharIdx);
    } else {
      typeTarget.textContent = current.slice(0, ++typeCharIdx);
    }

    let delay = typeDeleting ? 55 : 95;
    if (!typeDeleting && typeCharIdx === current.length) {
      delay = 1800; typeDeleting = true;
    } else if (typeDeleting && typeCharIdx === 0) {
      typeDeleting = false;
      typeIdx = (typeIdx + 1) % typeWords.length;
      delay = 400;
    }
    setTimeout(typeWrite, delay);
  }
  if (typeTarget) setTimeout(typeWrite, 600);

  // ═══════════════════════════════════════════════════
  // FEATURE 5: Animated Counters
  // ═══════════════════════════════════════════════════
  function animateCounter(el) {
    const target = parseInt(el.getAttribute('data-count') || el.textContent, 10);
    if (isNaN(target) || target === 0) return;
    let current = 0;
    const step = Math.max(1, Math.ceil(target / 50));
    const interval = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString();
      if (current >= target) clearInterval(interval);
    }, 30);
  }

  const counterObserver = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        animateCounter(e.target);
        counterObserver.unobserve(e.target);
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('[data-count]').forEach(el => counterObserver.observe(el));

  // ═══════════════════════════════════════════════════
  // FEATURE 6: Scroll Reveal Animations
  // ═══════════════════════════════════════════════════
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach((e, i) => {
      if (e.isIntersecting) {
        setTimeout(() => e.target.classList.add('visible'), i * 60);
        revealObserver.unobserve(e.target);
      }
    });
  }, { threshold: 0.08 });

  document.querySelectorAll('.reveal').forEach(el => revealObserver.observe(el));

  // ═══════════════════════════════════════════════════
  // FEATURE 7: Back to Top Button
  // ═══════════════════════════════════════════════════
  const backToTop = document.getElementById('back-to-top');
  if (backToTop) {
    window.addEventListener('scroll', () => {
      backToTop.classList.toggle('visible', window.scrollY > 360);
    }, { passive: true });

    backToTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // ═══════════════════════════════════════════════════
  // FEATURE 8: Quick Apply Modal
  // ═══════════════════════════════════════════════════
  const modal = document.getElementById('quick-apply-modal');
  const modalClose = document.getElementById('modal-close');
  const modalCancel = document.getElementById('modal-cancel-btn');
  const modalSubmit = document.getElementById('modal-submit-btn');
  const modalJobId = document.getElementById('modal-job-id');
  const modalJobTitle = document.getElementById('modal-job-title');
  const modalJobCompany = document.getElementById('modal-job-company');
  const coverLetterTextarea = document.getElementById('quick-cover-letter');
  const charCount = document.getElementById('char-count');
  const modalError = document.getElementById('modal-error');

  function openModal(jobId, title, company) {
    if (!modal) return;
    modalJobId.value = jobId;
    modalJobTitle.textContent = title;
    modalJobCompany.textContent = company;
    coverLetterTextarea.value = '';
    charCount.textContent = '0';
    if (modalError) { modalError.style.display = 'none'; modalError.textContent = ''; }
    modal.classList.add('open');
    document.body.style.overflow = 'hidden';
    setTimeout(() => coverLetterTextarea.focus(), 350);
  }

  function closeModal() {
    if (!modal) return;
    modal.classList.remove('open');
    document.body.style.overflow = '';
  }

  // Quick apply buttons
  document.querySelectorAll('[data-quick-apply]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      openModal(btn.dataset.jobId, btn.dataset.jobTitle, btn.dataset.jobCompany);
    });
  });

  if (modalClose) modalClose.addEventListener('click', closeModal);
  if (modalCancel) modalCancel.addEventListener('click', closeModal);
  if (modal) {
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });
  }

  if (coverLetterTextarea && charCount) {
    coverLetterTextarea.addEventListener('input', () => {
      const len = coverLetterTextarea.value.length;
      charCount.textContent = len;
      charCount.style.color = len >= 20 ? 'var(--success)' : 'var(--danger)';
    });
  }

  if (modalSubmit) {
    modalSubmit.addEventListener('click', async () => {
      const jobId = modalJobId ? modalJobId.value : '';
      const coverLetter = coverLetterTextarea ? coverLetterTextarea.value.trim() : '';

      if (coverLetter.length < 20) {
        if (modalError) { modalError.textContent = '⚠️ Cover letter must be at least 20 characters.'; modalError.style.display = 'flex'; }
        return;
      }

      modalSubmit.textContent = '⏳ Submitting...';
      modalSubmit.disabled = true;

      try {
        const csrfToken = document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';
        const res = await fetch(`/jobs/${jobId}/quick-apply/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-CSRFToken': csrfToken },
          body: `cover_letter=${encodeURIComponent(coverLetter)}`
        });
        const data = await res.json();

        if (data.success) {
          closeModal();
          showToast(data.message || 'Applied successfully!', 'success');
          // Disable the quick-apply button for this job
          document.querySelectorAll(`[data-job-id="${jobId}"]`).forEach(btn => {
            btn.textContent = '✅ Applied';
            btn.disabled = true;
            btn.style.opacity = '0.6';
          });
        } else {
          if (modalError) { modalError.textContent = '⚠️ ' + (data.error || 'Error occurred'); modalError.style.display = 'flex'; }
        }
      } catch (err) {
        if (modalError) { modalError.textContent = '⚠️ Network error. Please try again.'; modalError.style.display = 'flex'; }
      } finally {
        modalSubmit.textContent = '🚀 Submit Application';
        modalSubmit.disabled = false;
      }
    });
  }

  // ═══════════════════════════════════════════════════
  // FEATURE 9: Share Job Button (Copy Link)
  // ═══════════════════════════════════════════════════
  document.querySelectorAll('[data-share-job]').forEach(btn => {
    btn.addEventListener('click', () => {
      const url = btn.dataset.url || window.location.href;
      navigator.clipboard.writeText(url).then(() => {
        const orig = btn.innerHTML;
        btn.innerHTML = '✅ Link Copied!';
        btn.classList.add('copied');
        setTimeout(() => { btn.innerHTML = orig; btn.classList.remove('copied'); }, 2000);
      }).catch(() => {
        // Fallback
        const input = document.createElement('input');
        input.value = url; document.body.appendChild(input);
        input.select(); document.execCommand('copy');
        document.body.removeChild(input);
        showToast('Link copied to clipboard!', 'success');
      });
    });
  });

  // ═══════════════════════════════════════════════════
  // FEATURE 10: AJAX Save Job (heart toggle)
  // ═══════════════════════════════════════════════════
  document.querySelectorAll('[data-save-job]').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      e.preventDefault();
      const jobId = btn.dataset.jobId;
      if (!jobId) return;
      const csrfToken = document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';

      btn.style.opacity = '0.5'; btn.style.pointerEvents = 'none';
      try {
        const res = await fetch(`/jobs/${jobId}/save/`, {
          method: 'POST',
          headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': csrfToken }
        });
        const data = await res.json();
        if (data.saved) {
          btn.innerHTML = '🔖 Saved';
          btn.classList.add('badge-success');
        } else {
          btn.innerHTML = '🔖 Save';
          btn.classList.remove('badge-success');
        }
        showToast(data.message, data.saved ? 'success' : 'info');
      } catch (err) {
        showToast('Failed to save job', 'error');
      } finally {
        btn.style.opacity = ''; btn.style.pointerEvents = '';
      }
    });
  });

  // ─── Navbar Scroll Effect ──────────────────────────
  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      navbar.classList.toggle('scrolled', window.scrollY > 20);
    }, { passive: true });
  }

  // ─── Skill Match Bar Animation ────────────────────
  const skillFills = document.querySelectorAll('.skill-match-fill');
  const fillObserver = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        const pct = e.target.getAttribute('data-pct') || '0';
        setTimeout(() => { e.target.style.width = pct + '%'; }, 100);
        fillObserver.unobserve(e.target);
      }
    });
  }, { threshold: 0.5 });
  skillFills.forEach(el => { el.style.width = '0'; fillObserver.observe(el); });

  // ─── Profile Completion Bar ───────────────────────
  const pcFill = document.querySelector('.pc-fill');
  if (pcFill) {
    const pct = pcFill.getAttribute('data-pct') || '0';
    setTimeout(() => { pcFill.style.width = pct + '%'; }, 500);
  }

  // ─── Toast Notifications ──────────────────────────
  document.querySelectorAll('.toast-close').forEach(btn => {
    btn.addEventListener('click', () => dismissToast(btn.closest('.toast')));
  });

  // Auto-dismiss after 5s
  document.querySelectorAll('.toast').forEach(toast => {
    setTimeout(() => dismissToast(toast), 5000);
  });

  function dismissToast(toast) {
    if (!toast) return;
    toast.style.opacity = '0'; toast.style.transform = 'translateX(40px)';
    setTimeout(() => toast.remove(), 300);
  }

  // ─── Toast show helper ────────────────────────────
  window.showToast = function (message, type = 'info') {
    let container = document.getElementById('messages-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'messages-container';
      container.className = 'messages-container';
      document.body.appendChild(container);
    }
    const icons = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `<span class="toast-icon">${icons[type] || 'ℹ️'}</span><span>${escapeHtml(message)}</span><button class="toast-close" aria-label="Close">✕</button>`;
    container.appendChild(toast);
    toast.querySelector('.toast-close').addEventListener('click', () => dismissToast(toast));
    setTimeout(() => dismissToast(toast), 5000);
  };

  // ─── Mobile Filter Sheet ──────────────────────────
  const filterToggleBtn = document.getElementById('filter-toggle-btn');
  const filterSheet = document.getElementById('filter-sheet');
  const filterSheetClose = document.getElementById('filter-sheet-close');

  if (filterToggleBtn && filterSheet) {
    filterToggleBtn.addEventListener('click', () => filterSheet.classList.add('open'));
    if (filterSheetClose) filterSheetClose.addEventListener('click', () => filterSheet.classList.remove('open'));
    filterSheet.addEventListener('click', (e) => { if (e.target === filterSheet) filterSheet.classList.remove('open'); });
  }

  // ─── Confirm Delete ────────────────────────────────
  document.querySelectorAll('[data-confirm]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const msg = btn.dataset.confirm;
      if (!confirm(msg)) e.preventDefault();
    });
  });

  // ─── Form filter auto submit ───────────────────────
  document.querySelectorAll('[data-auto-submit]').forEach(select => {
    select.addEventListener('change', () => select.closest('form').submit());
  });

  // ─── Deadline countdown badges ────────────────────
  document.querySelectorAll('[data-deadline]').forEach(el => {
    const days = parseInt(el.getAttribute('data-deadline'), 10);
    if (isNaN(days)) return;
    if (days < 0) {
      el.textContent = 'Expired';
      el.className = el.className + ' deadline-urgent';
    } else if (days <= 5) {
      el.textContent = `${days}d left`;
      el.classList.add('deadline-urgent');
    } else if (days <= 15) {
      el.textContent = `${days}d left`;
      el.classList.add('deadline-soon');
    } else {
      el.textContent = `${days}d left`;
      el.classList.add('deadline-ok');
    }
  });

  // ─── Keyboard ESC for modals ──────────────────────
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeModal && closeModal();
      if (filterSheet) filterSheet.classList.remove('open');
      if (searchDropdown) searchDropdown.classList.remove('active');
    }
  });

  // ─── Bulk Applicant Actions ────────────────────────
  const selectAllApps = document.getElementById('selectAllApps');
  const appCheckboxes = document.querySelectorAll('.app-checkbox');
  const applyBulkStatusBtn = document.getElementById('applyBulkStatusBtn');
  const bulkStatusSelect = document.getElementById('bulkStatus');

  if (selectAllApps) {
    selectAllApps.addEventListener('change', () => {
      appCheckboxes.forEach(cb => cb.checked = selectAllApps.checked);
    });
  }

  if (applyBulkStatusBtn) {
    applyBulkStatusBtn.addEventListener('click', async () => {
      const selected = Array.from(appCheckboxes).filter(cb => cb.checked).map(cb => parseInt(cb.value));
      const status = bulkStatusSelect ? bulkStatusSelect.value : '';
      const jobId = applyBulkStatusBtn.dataset.jobId;

      if (selected.length === 0) {
        showToast('Please select at least one application.', 'warning');
        return;
      }
      if (!status) {
        showToast('Please select a status to apply.', 'warning');
        return;
      }

      applyBulkStatusBtn.textContent = 'Applying...';
      applyBulkStatusBtn.disabled = true;

      try {
        const csrfToken = document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';
        const res = await fetch(`/jobs/${jobId}/applications/bulk/`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
          },
          body: JSON.stringify({ application_ids: selected, status: status })
        });
        const data = await res.json();
        if (data.success) {
          showToast(`Successfully updated ${selected.length} applications!`, 'success');
          setTimeout(() => window.location.reload(), 1000);
        } else {
          showToast('Failed: ' + (data.error || 'Unknown error'), 'error');
        }
      } catch (err) {
        showToast('Network error while updating applications.', 'error');
      } finally {
        applyBulkStatusBtn.textContent = 'Apply to Selected';
        applyBulkStatusBtn.disabled = false;
      }
    });
  }

  // ─── Utility ─────────────────────────────────────
  function escapeHtml(str) {
    const d = document.createElement('div');
    d.appendChild(document.createTextNode(str));
    return d.innerHTML;
  }

  // ═══════════════════════════════════════════════════
  // 20 NEW UI IMPLEMENTATIONS JS LOGIC
  // ═══════════════════════════════════════════════════

  // 1. Scroll Progress Bar
  const scrollProgress = document.getElementById('scroll-progress');
  if (scrollProgress) {
    window.addEventListener('scroll', () => {
      const scrollPx = document.documentElement.scrollTop;
      const winHeightPx = document.documentElement.scrollHeight - document.documentElement.clientHeight;
      const scrolled = `${(scrollPx / winHeightPx) * 100}%`;
      scrollProgress.style.width = scrolled;
    }, { passive: true });
  }

  // 2. Offline State Banner
  const offlineBanner = document.getElementById('offline-banner');
  if (offlineBanner) {
    window.addEventListener('online', () => offlineBanner.style.display = 'none');
    window.addEventListener('offline', () => offlineBanner.style.display = 'block');
    if (!navigator.onLine) offlineBanner.style.display = 'block';
  }

  // 3. Button Ripple Effect Logic
  document.querySelectorAll('.btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
      this.classList.remove('ripple-active');
      void this.offsetWidth; // trigger reflow
      this.classList.add('ripple-active');
    });
  });

  // 4. Pull-to-Refresh Indicator (Mobile)
  const ptrIndicator = document.getElementById('ptr-indicator');
  if (ptrIndicator) {
    let touchStartY = 0;
    document.addEventListener('touchstart', e => touchStartY = e.touches[0].clientY, {passive: true});
    document.addEventListener('touchmove', e => {
      if (window.scrollY === 0 && e.touches[0].clientY > touchStartY + 50) {
        ptrIndicator.style.height = '40px';
      }
    }, {passive: true});
    document.addEventListener('touchend', () => {
      if (ptrIndicator.style.height === '40px') {
        ptrIndicator.innerHTML = '↻ Refreshing...';
        setTimeout(() => window.location.reload(), 500);
      }
    });
  }

  // 5. Dynamic "Time-Ago" Timestamps
  function timeAgo(date) {
    const seconds = Math.floor((new Date() - date) / 1000);
    let interval = seconds / 31536000;
    if (interval > 1) return Math.floor(interval) + " years ago";
    interval = seconds / 2592000;
    if (interval > 1) return Math.floor(interval) + " months ago";
    interval = seconds / 86400;
    if (interval > 1) return Math.floor(interval) + " days ago";
    interval = seconds / 3600;
    if (interval > 1) return Math.floor(interval) + " hours ago";
    interval = seconds / 60;
    if (interval > 1) return Math.floor(interval) + " mins ago";
    return Math.floor(seconds) + " secs ago";
  }
  document.querySelectorAll('[data-time-ago]').forEach(el => {
    const d = new Date(el.getAttribute('data-time-ago'));
    if (!isNaN(d)) el.textContent = timeAgo(d);
  });

  // 6. Glassmorphism Password Strength Meter
  const pwdInput = document.getElementById('id_password1') || document.querySelector('input[type="password"]');
  const pwdMeter = document.querySelector('.pwd-meter');
  const pwdSegments = document.querySelectorAll('.pwd-segment');
  const pwdText = document.querySelector('.pwd-text');
  if (pwdInput && pwdMeter) {
    pwdInput.addEventListener('input', () => {
      const val = pwdInput.value;
      let strength = 0;
      if (val.length > 5) strength += 1;
      if (val.length > 8) strength += 1;
      if (/[A-Z]/.test(val) && /[a-z]/.test(val)) strength += 1;
      if (/\d/.test(val)) strength += 1;
      if (/[^A-Za-z0-9]/.test(val)) strength += 1;

      pwdSegments.forEach(s => s.style.background = 'transparent');
      if (strength >= 1) pwdSegments[0].style.background = 'var(--danger)';
      if (strength >= 2) { pwdSegments[0].style.background = 'var(--warning)'; pwdSegments[1].style.background = 'var(--warning)'; }
      if (strength >= 3) { pwdSegments[0].style.background = '#84cc16'; pwdSegments[1].style.background = '#84cc16'; pwdSegments[2].style.background = '#84cc16'; }
      if (strength >= 4) { pwdSegments.forEach(s => s.style.background = 'var(--success)'); }

      if(pwdText) {
        if(strength === 0) pwdText.textContent = '';
        else if(strength <= 1) pwdText.textContent = 'Weak';
        else if(strength <= 2) pwdText.textContent = 'Fair';
        else if(strength <= 3) pwdText.textContent = 'Good';
        else pwdText.textContent = 'Strong';
      }
    });
  }

  // 7. Drag-and-Drop File Upload Zone
  const dropZone = document.querySelector('.drop-zone');
  const fileInput = document.querySelector('.drop-zone input[type="file"]');
  if (dropZone && fileInput) {
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eName => {
      dropZone.addEventListener(eName, e => { e.preventDefault(); e.stopPropagation(); }, false);
    });
    ['dragenter', 'dragover'].forEach(eName => dropZone.addEventListener(eName, () => dropZone.classList.add('dragover'), false));
    ['dragleave', 'drop'].forEach(eName => dropZone.addEventListener(eName, () => dropZone.classList.remove('dragover'), false));
    dropZone.addEventListener('drop', e => {
      const files = e.dataTransfer.files;
      if (files.length) { fileInput.files = files; dropZone.querySelector('p').textContent = files[0].name; }
    });
    fileInput.addEventListener('change', function() {
      if (this.files.length) dropZone.querySelector('p').textContent = this.files[0].name;
    });
  }

  // 8. Live Character Counter for any textarea with data-max-char
  document.querySelectorAll('textarea[data-max-char]').forEach(ta => {
    const max = parseInt(ta.getAttribute('data-max-char'), 10);
    const display = document.querySelector(`#${ta.id}-counter`);
    if(display) {
      ta.addEventListener('input', () => {
        const len = ta.value.length;
        display.textContent = `${len}/${max}`;
        display.style.color = len > max ? 'var(--danger)' : 'var(--text-muted)';
      });
    }
  });

});
