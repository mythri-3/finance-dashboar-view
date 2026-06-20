document.addEventListener('DOMContentLoaded', () => {
  const messages = document.querySelectorAll('[data-toast]');
  if (!messages.length) return;

  messages.forEach((toast) => {
    const closeButton = toast.querySelector('button[aria-label="Close notification"]');
    const timeoutId = setTimeout(() => toast.remove(), 2000);

    if (closeButton) {
      closeButton.addEventListener('click', () => {
        clearTimeout(timeoutId);
        toast.remove();
      });
    }
  });
});
