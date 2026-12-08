(() => {
  // 正式な受付用メールアドレスを設定すると、確認画面からメールアプリを開けます。
  const recipient = '';
  const canCompose = /^[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}$/.test(recipient);
  const form = document.querySelector('#contactform');
  const plan = form.querySelector('#plan');
  const message = form.querySelector('#message');
  const review = document.querySelector('#review');
  const draft = review.querySelector('#draft');
  const compose = review.querySelector('#compose');
  const feedback = review.querySelector('#feedback');

  if (canCompose) {
    document.querySelector('#delivery-note').textContent =
      '下書きを確認後、メールアプリで送信してください。このページからは送信されません。';
  }

  function edit() {
    review.hidden = true;
    form.hidden = false;
    feedback.textContent = '';
    compose.removeAttribute('href');
  }

  document.querySelectorAll('a[data-plan][href="#contact"]').forEach(link => {
    link.addEventListener('click', () => {
      edit();
      plan.value = link.dataset.plan;
    });
  });
  review.querySelector('#edit').addEventListener('click', () => {
    edit();
    plan.focus();
  });
  message.addEventListener('input', () => message.setCustomValidity(''));
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (!message.value.trim()) {
      message.setCustomValidity('ご相談内容をご入力ください。');
      message.reportValidity();
      return;
    }
    draft.value = [
      'Wegbahn INHOUSEについてのご相談',
      '',
      '会社名・屋号　' + form.querySelector('#company').value.trim(),
      'お名前　' + form.querySelector('#person').value.trim(),
      'メールアドレス　' + form.querySelector('#email').value.trim(),
      'ご検討のプラン　' + plan.selectedOptions[0].textContent,
      '',
      message.value.trim()
    ].join('\n');
    let help = '送信先が未設定です。下書きはお手元にコピーして保管できます。';
    if (canCompose) {
      const subject = encodeURIComponent('Wegbahn INHOUSEについてのご相談');
      const mail = 'mailto:' + recipient + '?subject=' + subject;
      const body = '&body=' + encodeURIComponent(draft.value.replace(/\n/g, '\r\n'));
      const fits = mail.length + body.length <= 1800;
      compose.href = fits ? mail + body : mail;
      compose.hidden = false;
      help = (fits ? '' : '長文のため、下書きをコピーしてメール本文に貼り付けてください。') +
        'メールアプリで宛先と本文を確認し、送信してください。宛先は ' + recipient + ' です。';
    }
    review.querySelector('#delivery-help').textContent = help;
    form.hidden = true;
    review.hidden = false;
    draft.focus();
  });
  review.querySelector('#copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(draft.value);
      feedback.textContent = '下書きをコピーしました。Wegbahnには未送信です。';
    } catch {
      draft.focus();
      draft.select();
      feedback.textContent = '選択した文章を端末のコピー操作で保存してください。未送信です。';
    }
  });
  form.querySelector('fieldset').disabled = false;
})();
