const game = {
  scores: [0, 0],
  winnerIndex: null,
};

const scoreLimitInput = document.querySelector("#score-limit");
const statusText = document.querySelector("#status-text");
const statusBox = document.querySelector(".match-status");
const resetButton = document.querySelector("#reset-button");
const playerNameInputs = [
  document.querySelector("#player-1-name"),
  document.querySelector("#player-2-name"),
];
const scoreOutputs = [
  document.querySelector("#player-1-score"),
  document.querySelector("#player-2-score"),
];
const playerCards = [...document.querySelectorAll("[data-player-card]")];
const scoreButtons = [...document.querySelectorAll("[data-player][data-change]")];

function getScoreLimit() {
  const limit = Number.parseInt(scoreLimitInput.value, 10);
  return Number.isFinite(limit) && limit > 0 ? limit : 1;
}

function getPlayerName(index) {
  const name = playerNameInputs[index].value.trim();
  return name || `Jugador ${index + 1}`;
}

function getLeaderText() {
  const [firstScore, secondScore] = game.scores;

  if (firstScore === secondScore) {
    return "Partida empatada";
  }

  const leaderIndex = firstScore > secondScore ? 0 : 1;
  const difference = Math.abs(firstScore - secondScore);
  return `${getPlayerName(leaderIndex)} lidera por ${difference}`;
}

function checkWinner() {
  const limit = getScoreLimit();
  game.winnerIndex = game.scores.findIndex((score) => score >= limit);
}

function updateScreen() {
  scoreOutputs.forEach((output, index) => {
    output.value = game.scores[index];
    output.textContent = game.scores[index];
  });

  playerCards.forEach((card, index) => {
    card.classList.toggle("is-winner", index === game.winnerIndex);
  });

  const hasWinner = game.winnerIndex !== -1 && game.winnerIndex !== null;
  statusBox.classList.toggle("winner", hasWinner);

  if (hasWinner) {
    statusText.textContent = `Ganador: ${getPlayerName(game.winnerIndex)}`;
  } else {
    statusText.textContent = `Meta: ${getScoreLimit()} carambolas | ${getLeaderText()}`;
  }

  scoreButtons.forEach((button) => {
    button.disabled = hasWinner;
  });
}

function changeScore(playerIndex, amount) {
  if (game.winnerIndex !== null && game.winnerIndex !== -1) {
    return;
  }

  game.scores[playerIndex] = Math.max(0, game.scores[playerIndex] + amount);
  checkWinner();
  updateScreen();
}

function resetGame() {
  game.scores = [0, 0];
  game.winnerIndex = null;
  updateScreen();
}

scoreButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const playerIndex = Number.parseInt(button.dataset.player, 10);
    const amount = Number.parseInt(button.dataset.change, 10);
    changeScore(playerIndex, amount);
  });
});

playerNameInputs.forEach((input) => {
  input.addEventListener("input", updateScreen);
});

scoreLimitInput.addEventListener("input", () => {
  checkWinner();
  updateScreen();
});

resetButton.addEventListener("click", resetGame);

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js").catch((error) => {
      console.error("No se pudo registrar el service worker.", error);
    });
  });
}

updateScreen();
