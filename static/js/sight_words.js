const soundToggle = document.querySelector('#sound-toggle');
const soundStatus = document.querySelector('#sound-status');
const readButtons = [...document.querySelectorAll('.read-word-button')];
let soundEnabled = false;

soundToggle.addEventListener('click', () => {
  soundEnabled = !soundEnabled;
  soundToggle.setAttribute('aria-pressed', String(soundEnabled));
  soundToggle.textContent = `Sound: ${soundEnabled ? 'On' : 'Off'}`;
  if (!soundEnabled && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
  soundStatus.textContent = soundEnabled ? 'Sound is on. Choose Read aloud on a word card.' : 'Sound is off.';
});

readButtons.forEach((button) => {
  button.addEventListener('click', () => {
    if (!soundEnabled) {
      soundStatus.textContent = 'Turn sound on to hear the word and its description.';
      return;
    }

    if (!('speechSynthesis' in window)) {
      soundStatus.textContent = 'Speech is not available in this browser.';
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(
      `${button.dataset.word}. ${button.dataset.description}`,
    );
    utterance.rate = 0.85;
    utterance.onstart = () => {
      soundStatus.textContent = `Reading ${button.dataset.word}.`;
    };
    utterance.onend = () => {
      if (soundEnabled) soundStatus.textContent = 'Choose another word to read.';
    };
    utterance.onerror = () => {
      soundStatus.textContent = 'Speech could not play. Check your browser audio settings.';
    };
    window.speechSynthesis.speak(utterance);
  });
});
