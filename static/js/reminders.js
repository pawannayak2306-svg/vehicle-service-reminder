/**
 * Service Reminders: Date/Km Field Toggle, Filter, and Completion Modal.
 * Module 4: Vehicle Management and Reminders (Member 4)
 */

function closeCompleteModal() {
  const modal = document.getElementById("completeServiceModal");
  if (modal) {
    modal.classList.remove("open");
    modal.setAttribute("aria-hidden", "true");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  // 1. Toggle Date vs Kilometres fields based on reminder_mode
  const modeSelect = document.getElementById("reminder_mode");
  const dateGroup = document.getElementById("dateFieldGroup");
  const kmGroup = document.getElementById("kmFieldGroup");
  const dateInput = document.getElementById("next_service_date");
  const kmInput = document.getElementById("due_km");

  function syncReminderFields() {
    if (!modeSelect) return;
    const mode = modeSelect.value;
    const showDate = mode === "date" || mode === "both";
    const showKm = mode === "km" || mode === "both";

    dateGroup.classList.toggle("hidden", !showDate);
    kmGroup.classList.toggle("hidden", !showKm);
    dateInput.required = showDate;
    kmInput.required = showKm;
  }

  if (modeSelect) {
    modeSelect.addEventListener("change", syncReminderFields);
    syncReminderFields();
  }

  // 2. Filter reminders table by urgency
  const urgencyFilter = document.getElementById("urgencyFilter");
  if (urgencyFilter) {
    urgencyFilter.addEventListener("change", () => {
      const selected = urgencyFilter.value;
      document.querySelectorAll(".reminder-row").forEach((row) => {
        const match = selected === "all" || row.dataset.urgency === selected;
        row.style.display = match ? "" : "none";
      });
    });
  }

  // 3. Open Mark Completed modal
  const completeModal = document.getElementById("completeServiceModal");
  const completeForm = document.getElementById("completeServiceForm");
  const subtitle = document.getElementById("completeModalSubtitle");

  if (completeModal && completeForm) {
    document.querySelectorAll(".btn-complete-service").forEach((btn) => {
      btn.addEventListener("click", () => {
        completeForm.action = `/reminders/complete/${btn.dataset.id}`;
        subtitle.textContent = `${btn.dataset.vehicle} — ${btn.dataset.service}`;
        document.getElementById("comp_service_centre").value = btn.dataset.centre || "";
        document.getElementById("comp_completed_km").value = btn.dataset.km || "";

        completeModal.classList.add("open");
        completeModal.setAttribute("aria-hidden", "false");
      });
    });
  }
});
