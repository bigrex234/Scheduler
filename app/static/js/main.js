document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll('input[type="date"]').forEach(input => {
    if (!input.value && input.min) input.min = input.min;
  });
  document.querySelectorAll(".request-form").forEach(form => {
    form.addEventListener("submit", e => {
      const topic = form.querySelector('input[name="topic"]');
      if (!topic.value.trim()) { e.preventDefault(); topic.focus(); }
    });
  });
});
