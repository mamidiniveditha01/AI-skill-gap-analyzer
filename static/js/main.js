document.addEventListener('DOMContentLoaded', function () {
  /* ---------- mobile sidebar ---------- */
  var sidebar = document.getElementById('sidebar');
  var overlay = document.getElementById('sidebarOverlay');
  var openBtn = document.getElementById('sidebarOpen');
  var closeBtn = document.getElementById('sidebarClose');

  function openSidebar() {
    sidebar.classList.add('open');
    overlay.classList.add('active');
  }
  function closeSidebar() {
    sidebar.classList.remove('open');
    overlay.classList.remove('active');
  }
  if (openBtn) openBtn.addEventListener('click', openSidebar);
  if (closeBtn) closeBtn.addEventListener('click', closeSidebar);
  if (overlay) overlay.addEventListener('click', closeSidebar);
  document.querySelectorAll('.nav-link').forEach(function (link) {
    link.addEventListener('click', closeSidebar);
  });

  /* ---------- topbar: notifications + user menu ---------- */
  var bellBtn = document.getElementById('bellBtn');
  var notifPanel = document.getElementById('notifPanel');
  var userChip = document.getElementById('userChip');
  var userMenu = document.getElementById('userMenu');

  function toggle(panel) {
    panel.classList.toggle('open');
  }
  if (bellBtn) bellBtn.addEventListener('click', function (e) {
    e.stopPropagation();
    userMenu.classList.remove('open');
    toggle(notifPanel);
  });
  if (userChip) userChip.addEventListener('click', function (e) {
    e.stopPropagation();
    notifPanel.classList.remove('open');
    toggle(userMenu);
  });
  document.addEventListener('click', function () {
    if (notifPanel) notifPanel.classList.remove('open');
    if (userMenu) userMenu.classList.remove('open');
  });

  /* ---------- scrollspy active nav state ---------- */
  var navLinks = document.querySelectorAll('.nav-link[data-nav]');
  var sections = Array.prototype.slice.call(navLinks)
    .map(function (link) { return document.getElementById(link.dataset.nav); })
    .filter(Boolean);

  function updateActiveNav() {
    var scrollPos = window.scrollY + 120;
    var current = sections[0];
    sections.forEach(function (section) {
      if (section.offsetTop <= scrollPos) current = section;
    });
    navLinks.forEach(function (link) {
      link.classList.toggle('active', current && link.dataset.nav === current.id);
    });
  }
  if (sections.length) {
    window.addEventListener('scroll', updateActiveNav, { passive: true });
    updateActiveNav();
  }

  /* ---------- learning streak (localStorage) ---------- */
  var streakEl = document.getElementById('streakCount');
  if (streakEl) {
    var today = new Date().toISOString().slice(0, 10);
    var streak = parseInt(localStorage.getItem('sga_streak') || '1', 10);
    var lastVisit = localStorage.getItem('sga_last_visit');
    if (lastVisit !== today) {
      var yesterday = new Date(Date.now() - 86400000).toISOString().slice(0, 10);
      streak = lastVisit === yesterday ? streak + 1 : 1;
      localStorage.setItem('sga_streak', String(streak));
      localStorage.setItem('sga_last_visit', today);
    }
    streakEl.textContent = streak;
  }

  /* ---------- profile display name (localStorage, cosmetic only) ---------- */
  var nameInput = document.getElementById('displayNameInput');
  var saveProfileBtn = document.getElementById('saveProfileBtn');
  if (nameInput) {
    nameInput.value = localStorage.getItem('sga_display_name') || '';
  }
  if (saveProfileBtn) {
    saveProfileBtn.addEventListener('click', function () {
      localStorage.setItem('sga_display_name', nameInput.value.trim());
      saveProfileBtn.textContent = 'Saved!';
      setTimeout(function () { saveProfileBtn.innerHTML = saveProfileBtn.innerHTML.replace('Saved!', 'Save'); }, 1500);
    });
  }

  /* ---------- settings: reminders toggle + accent color ---------- */
  var remindersToggle = document.getElementById('settingReminders');
  if (remindersToggle) {
    remindersToggle.checked = localStorage.getItem('sga_reminders') !== 'off';
    remindersToggle.addEventListener('change', function () {
      localStorage.setItem('sga_reminders', remindersToggle.checked ? 'on' : 'off');
    });
  }

  var accentSwatches = document.querySelectorAll('.accent-swatch');
  var savedAccent = localStorage.getItem('sga_accent') || 'blue';
  var accentMap = { blue: '#2f6fed', teal: '#14b8a6', yellow: '#ffc93c' };

  function applyAccent(accent) {
    document.documentElement.style.setProperty('--blue', accentMap[accent] || accentMap.blue);
    accentSwatches.forEach(function (s) { s.classList.toggle('active', s.dataset.accent === accent); });
  }
  if (accentSwatches.length) {
    applyAccent(savedAccent);
    accentSwatches.forEach(function (swatch) {
      swatch.addEventListener('click', function () {
        localStorage.setItem('sga_accent', swatch.dataset.accent);
        applyAccent(swatch.dataset.accent);
      });
    });
  }
});
