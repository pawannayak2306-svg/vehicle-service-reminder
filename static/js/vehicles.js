/**
 * Vehicle Edit Modal Handler.
 * Module 4: Vehicle Management and Reminders (Member 4)
 */

function closeEditVehicleModal() {
  const modal = document.getElementById("editVehicleModal");
  if (modal) {
    modal.classList.remove("open");
    modal.setAttribute("aria-hidden", "true");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const modal = document.getElementById("editVehicleModal");
  const form = document.getElementById("editVehicleForm");
  if (!modal || !form) return;

  document.querySelectorAll(".btn-edit-vehicle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.id;
      form.action = `/vehicles/edit/${id}`;
      document.getElementById("edit_vehicle_name").value = btn.dataset.name;
      document.getElementById("edit_brand").value = btn.dataset.brand;
      document.getElementById("edit_model").value = btn.dataset.model;
      document.getElementById("edit_registration_number").value = btn.dataset.reg;
      document.getElementById("edit_fuel_type").value = btn.dataset.fuel;
      document.getElementById("edit_purchase_date").value = btn.dataset.date;
      document.getElementById("edit_current_km").value = btn.dataset.km;

      modal.classList.add("open");
      modal.setAttribute("aria-hidden", "false");
    });
  });
});
