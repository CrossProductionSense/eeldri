// 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
/**
 * Quantum Circuit Studio - Global Keyboard Shortcuts
 */

document.addEventListener('keydown', function (e) {
  // Ignore keystrokes when typing inside text inputs or textareas
  const activeTag = document.activeElement ? document.activeElement.tagName.toLowerCase() : '';
  if (activeTag === 'textarea' || activeTag === 'input') {
    return;
  }

  // Ctrl+Z or Cmd+Z for Undo
  if ((e.ctrlKey || e.metaKey) && !e.shiftKey && (e.key === 'z' || e.key === 'Z')) {
    e.preventDefault();
    const undoBtn = document.getElementById('btn-undo');
    if (undoBtn) undoBtn.click();
  }

  // Ctrl+Y or Ctrl+Shift+Z for Redo
  if (((e.ctrlKey || e.metaKey) && (e.key === 'y' || e.key === 'Y')) ||
      ((e.ctrlKey || e.metaKey) && e.shiftKey && (e.key === 'z' || e.key === 'Z'))) {
    e.preventDefault();
    const redoBtn = document.getElementById('btn-redo');
    if (redoBtn) redoBtn.click();
  }

  // Delete or Backspace to delete selected gate
  if (e.key === 'Delete' || e.key === 'Backspace') {
    const deleteBtn = document.getElementById('btn-delete-selected');
    if (deleteBtn) {
      e.preventDefault();
      deleteBtn.click();
    }
  }

  // Space to advance in Inspect mode
  if (e.key === ' ') {
    const nextBtn = document.getElementById('btn-inspect-next');
    if (nextBtn && !nextBtn.disabled) {
      e.preventDefault();
      nextBtn.click();
    }
  }
});
