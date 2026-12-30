document.addEventListener('DOMContentLoaded', () => {
  const searchForm = document.querySelector('#search-form');
  if (!searchForm) return;

  const origin = document.querySelector('#origin');
  const destination = document.querySelector('#destination');
  const modeInput = document.querySelector('#mode-input');
  const tripInput = document.querySelector('#trip-input');
  const returnField = document.querySelector('#return-field');
  const tripToggle = document.querySelector('#trip-toggle');
  const activeMode = () => document.querySelector('.mode-tab[aria-selected="true"]')?.dataset.mode;

  const syncTripControls = () => {
    const isBus = activeMode() === 'bus';
    tripToggle.hidden = isBus;
    returnField.hidden = isBus || tripInput.value === 'oneway';
  };
  syncTripControls();

  document.querySelectorAll('.mode-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      modeInput.value = tab.dataset.mode;
      document.querySelectorAll('.mode-tab').forEach((item) => {
        item.setAttribute('aria-selected', String(item === tab));
      });
      document.querySelector('#passengers-label').textContent = tab.dataset.mode === 'bus' ? 'Passengers' : 'Travellers';
      if (tab.dataset.mode === 'bus' && tripInput.value === 'round') {
        tripInput.value = 'oneway';
        document.querySelectorAll('[data-trip]').forEach((item) => item.classList.toggle('selected', item.dataset.trip === 'oneway'));
      }
      syncTripControls();
    });
  });

  document.querySelectorAll('[data-trip]').forEach((button) => {
    button.addEventListener('click', () => {
      tripInput.value = button.dataset.trip;
      document.querySelectorAll('[data-trip]').forEach((item) => item.classList.toggle('selected', item === button));
      syncTripControls();
    });
  });

  document.querySelector('#swap-button').addEventListener('click', () => {
    [origin.value, destination.value] = [destination.value, origin.value];
  });

  document.querySelectorAll('.route-chip').forEach((button) => {
    button.addEventListener('click', () => {
      origin.value = button.dataset.from;
      destination.value = button.dataset.to;
    });
  });

  searchForm.addEventListener('submit', (event) => {
    if (origin.value.trim().toLocaleLowerCase() === destination.value.trim().toLocaleLowerCase()) {
      event.preventDefault();
      destination.setCustomValidity('Choose a different destination.');
      destination.reportValidity();
      destination.addEventListener('input', () => destination.setCustomValidity(''), { once: true });
    }
  });
});