(function () {
  const STORAGE_KEY = 'expense_theme';
  const root = document.documentElement;

  const getStoredTheme = () => {
    try { return localStorage.getItem(STORAGE_KEY); } catch { return null; }
  };

  const setStoredTheme = (theme) => {
    try { localStorage.setItem(STORAGE_KEY, theme); } catch {}
  };

  const resolveInitialTheme = () => {
    const stored = getStoredTheme();
    if (stored === 'dark' || stored === 'light') return stored;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  };

  const updateButtons = (theme) => {
    const isDark = theme === 'dark';
    document.querySelectorAll('.theme-toggle').forEach((btn) => {
      btn.setAttribute('aria-pressed', String(isDark));
      // Update only the text span if present, otherwise the full text
      const label = btn.querySelector('#theme-toggle-label') || btn.querySelector('span');
      if (label) {
        label.textContent = isDark ? 'Light Mode' : 'Dark Mode';
      } else {
        // Preserve SVG icon if any, only update text node
        const textNodes = Array.from(btn.childNodes).filter(n => n.nodeType === Node.TEXT_NODE);
        textNodes.forEach(n => { n.textContent = isDark ? ' Light Mode' : ' Dark Mode'; });
      }
    });
  };

  const applyTheme = (theme) => {
    root.classList.toggle('theme-dark', theme === 'dark');
    root.setAttribute('data-theme', theme);
    updateButtons(theme);
  };

  const toggleTheme = () => {
    const nextTheme = root.classList.contains('theme-dark') ? 'light' : 'dark';
    applyTheme(nextTheme);
    setStoredTheme(nextTheme);
  };

  document.addEventListener('DOMContentLoaded', () => {
    const initialTheme = resolveInitialTheme();
    applyTheme(initialTheme);

    document.querySelectorAll('.theme-toggle').forEach((btn) => {
      btn.addEventListener('click', toggleTheme);
    });

    // Animate progress bars on report page
    requestAnimationFrame(() => {
      document.querySelectorAll('.progress-bar-fill').forEach((bar) => {
        const targetWidth = bar.style.width;
        bar.style.width = '0%';
        setTimeout(() => { bar.style.width = targetWidth; }, 100);
      });
    });
  });
})();
