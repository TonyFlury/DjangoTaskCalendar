/* Server-reviewed rescheduling; confirmation remains a normal scoped POST. */
(() => {
    'use strict';
    const content = document.querySelector('.diary-date-recalculation');
    const dialog = document.querySelector('.diary-date-recalculation-dialog');
    if (!content || !dialog?.showModal) return;
    dialog.append(content);
    dialog.showModal();
})();
