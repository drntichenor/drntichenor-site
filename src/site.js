// Dr. Nathan Tichenor — site behavior: contact form and copy buttons.
(function () {
  // Contact form. On the live site (data-live) it sends through Web3Forms, which
  // emails the message to Nathan. In the Claude preview nothing is sent.
  var form = document.getElementById('contact-form');
  if (form) {
    var status = document.getElementById('form-status');
    var button = form.querySelector('button[type="submit"]');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var missing = ['f-name', 'f-email', 'f-msg'].filter(function (id) {
        return !document.getElementById(id).value.trim();
      });
      if (missing.length) {
        status.textContent = 'Add your name, email and a message to send.';
        document.getElementById(missing[0]).focus();
        return;
      }
      var email = document.getElementById('f-email');
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())) {
        status.textContent = 'Check the email address so I can reply.';
        email.focus();
        return;
      }
      if (!form.hasAttribute('data-live')) {
        status.textContent = 'Preview only. Nothing was sent. On the live site this goes to nathan@drntichenor.com.';
        form.reset();
        return;
      }
      var failed = function () {
        status.textContent = 'That did not send. Please email nathan@drntichenor.com directly.';
        button.disabled = false;
      };
      button.disabled = true;
      status.textContent = 'Sending...';
      fetch(form.action, { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form) })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (!d || !d.success) return failed();
          status.textContent = 'Thank you. Your message is on its way, and I will reply by email.';
          form.reset();
          button.disabled = false;
        })
        .catch(failed);
    });
  }

  // Copy buttons in the media kit: copy the text of the element named in data-copy.
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-copy]');
    if (!btn) return;
    var source = document.getElementById(btn.getAttribute('data-copy'));
    var note = btn.parentNode.querySelector('.copy-status');
    if (!source) return;
    var text = source.innerText.trim();
    var done = function (msg) { if (note) note.textContent = msg; };
    try {
      navigator.clipboard.writeText(text).then(
        function () { done('Copied'); },
        function () { selectText(source); done('Selected. Press Ctrl or Cmd + C.'); }
      );
    } catch (err) {
      selectText(source);
      done('Selected. Press Ctrl or Cmd + C.');
    }
  });

  function selectText(el) {
    var range = document.createRange();
    range.selectNodeContents(el);
    var sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }
})();
