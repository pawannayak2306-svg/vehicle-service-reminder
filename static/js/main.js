/**
 * Global Frontend Interactions & Client-Side Form Validation.
 * Module 1: Frontend Development (Member 1)
 */

document.addEventListener("DOMContentLoaded", () => {
  // 1. Mobile sidebar toggle
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (menuToggle && sidebar) {
    menuToggle.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  // 2. Delete confirmation prompts
  document.querySelectorAll("form.confirm-delete").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const msg = form.dataset.confirm || "Are you sure you want to delete this item?";
      if (!window.confirm(msg)) {
        event.preventDefault();
      }
    });
  });

  // 3. Client-side validation for forms with class 'validated-form'
  document.querySelectorAll("form.validated-form").forEach((form) => {
    form.addEventListener("submit", (event) => {
      let valid = true;
      form.querySelectorAll("[required]").forEach((input) => {
        if (input.closest(".hidden")) return; // Ignore hidden conditional fields
        if (!input.value.trim()) {
          input.classList.add("input-error");
          valid = false;
        } else {
          input.classList.remove("input-error");
        }
      });

      // Password match check on registration and profile pages
      const password =
        form.querySelector('input[name="password"]') ||
        form.querySelector('input[name="new_password"]');
      const confirm = form.querySelector('input[name="confirm_password"]');
      if (password && confirm && (password.value || confirm.value) && password.value !== confirm.value) {
        confirm.classList.add("input-error");
        valid = false;
        window.alert("Passwords do not match. Please check and try again.");
      }

      if (!valid) {
        event.preventDefault();
      }
    });
  });
});
