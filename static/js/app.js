document.addEventListener('DOMContentLoaded', () => {
  const navLinks = Array.from(document.querySelectorAll('.nav-links a'));
  navLinks.forEach((link) => {
    if (window.location.pathname === link.getAttribute('href')) {
      link.style.color = '#f8fafc';
    }
  });
});
