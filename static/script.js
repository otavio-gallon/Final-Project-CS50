document.addEventListener("DOMContentLoaded", () => {
  const flashMessages = document.querySelectorAll('.error[role="alert"]');

        document.querySelectorAll('#username, #password').forEach((input) => {
            input.addEventListener('input', () => {
                flashMessages.forEach((message) => {
                    message.remove();
                });
            });
        });
});
