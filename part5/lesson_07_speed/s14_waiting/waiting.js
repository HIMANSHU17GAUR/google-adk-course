// Honest words for a long silence. Only the clock decides.
const LATER = [
  [5, "Still waiting for the answer ..."],
  [10, "This takes longer than usual. You can also call us."],
];

function patience(show) {
  let clocks = [];
  const stop = () => clocks.forEach(clearTimeout);
  const news = () => {               // a message has arrived
    stop();
    clocks = LATER.map(([seconds, words]) =>
      setTimeout(show, seconds * 1000, words));
  };
  return { news, stop };
}
