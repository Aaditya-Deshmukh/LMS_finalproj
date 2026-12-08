const borrow = document.querySelector('input[name="borrow_date"]');
const due = document.querySelector('input[name="due_date"]');
if (borrow && due) {
  borrow.addEventListener("change", function () {
    due.min = borrow.value;
    if (!borrow.value) return;
    const next = new Date(borrow.value + "T00:00:00Z");
    next.setUTCDate(next.getUTCDate() + 14);
    const defaultDue = next.toISOString().split("T")[0];
    if (defaultDue.length === 10) due.value = defaultDue;
  });
}
