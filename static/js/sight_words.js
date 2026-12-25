const soundToggle = document.querySelector('#sound-toggle');
const soundStatus = document.querySelector('#sound-status');
const readButtons = document.querySelectorAll('.read-word-button');
const soundKey = 'alphabet-adventure.sight-words.sound';
const speech = window.speechSynthesis;
let soundEnabled = false;
let currentSpeech = null;

function showSoundState() {
  soundToggle.setAttribute('aria-pressed', String(soundEnabled));
  soundToggle.textContent = soundEnabled ? 'Sound: On' : 'Sound: Off';
  soundStatus.textContent = soundEnabled
    ? 'Sound is on. Choose Read aloud on a word card.'
    : 'Sound is off.';
}

function restoreSound() {
  try {
    soundEnabled = window.sessionStorage.getItem(soundKey) === 'true';
  } catch {
    // Storage may be blocked. Sound still works on the current page.
  }
  showSoundState();
}

function stopReading() {
  if (!currentSpeech) return;
  // Some voices dispatch a cancellation callback inside cancel().
  currentSpeech = null;
  speech.cancel();
}

soundToggle.addEventListener('click', () => {
  soundEnabled = !soundEnabled;
  if (!soundEnabled) stopReading();
  try {
    window.sessionStorage.setItem(soundKey, String(soundEnabled));
  } catch {
    // Keep the in-memory preference if storage is unavailable.
  }
  showSoundState();
});

function readCard({ word, description }) {
  if (!soundEnabled) {
    soundStatus.textContent = 'Turn sound on to hear the word and its description.';
    return;
  }
  if (!speech || !window.SpeechSynthesisUtterance) {
    soundStatus.textContent = 'Speech is not available in this browser.';
    return;
  }

  stopReading();
  const utterance = new window.SpeechSynthesisUtterance(word + '. ' + description);
  currentSpeech = utterance;
  utterance.lang = 'en-US';
  utterance.rate = 0.85;
  utterance.onstart = () => {
    if (currentSpeech === utterance) soundStatus.textContent = 'Reading ' + word + '.';
  };
  utterance.onend = () => {
    if (currentSpeech !== utterance) return;
    currentSpeech = null;
    soundStatus.textContent = 'Choose another word to read.';
  };
  utterance.onerror = ({ error }) => {
    if (currentSpeech !== utterance) return;
    currentSpeech = null;
    if (error === 'canceled' || error === 'interrupted') {
      showSoundState();
      return;
    }
    soundStatus.textContent = 'Speech could not play. Check your browser audio settings.';
  };
  speech.speak(utterance);
}

readButtons.forEach((button) => {
  button.addEventListener('click', () => readCard(button.dataset));
});

restoreSound();
window.addEventListener('pagehide', stopReading);
window.addEventListener('pageshow', (event) => {
  if (event.persisted) restoreSound();
});
