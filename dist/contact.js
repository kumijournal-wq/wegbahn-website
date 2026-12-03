'use strict';
const $ = id => document.getElementById(id);
const form = document.querySelector('form');
const preview = document.querySelector('section');
const statusLine = document.querySelector('[role=status]');
const value = id => $(id).value.trim();

for (const id of ['person', 'message']) {
  $(id).addEventListener('input', () => $(id).setCustomValidity(''));
}
form.addEventListener('submit', event => {
  event.preventDefault();
  if (value('website')) return;
  for (const id of ['person', 'message']) {
    $(id).setCustomValidity(value(id) ? '' : '空白以外の文字を入力してください。');
  }
  if (!form.reportValidity()) return;
  $('draft').value = [
    '合同会社Wegbahn ご担当者様', '',
    '【ご相談の分野】' + value('topic'), '', value('message'), '',
    ...(value('company') ? ['会社名・屋号　' + value('company')] : []),
    'お名前　' + value('person'), 'メールアドレス　' + value('email')
  ].join('\n');
  statusLine.textContent = '';
  form.hidden = true;
  preview.hidden = false;
  $('review').focus();
});
$('edit').addEventListener('click', () => {
  preview.hidden = true;
  form.hidden = false;
  $('company').focus();
});
$('copy').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText($('draft').value);
    statusLine.textContent = '下書きをコピーしました。送信はされていません。';
  } catch {
    $('draft').focus();
    $('draft').select();
    statusLine.textContent = '自動でコピーできませんでした。選択された文章を端末のコピー操作で保存してください。';
  }
});
document.querySelector('fieldset').disabled = false;
if(location.hash==='#privacy') document.getElementById('privacy').open=true;
