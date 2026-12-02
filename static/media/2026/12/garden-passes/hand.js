const game = document.querySelector('.game');
function settle() {
  const letter = game.querySelector('[name=letter]:checked').value;
  const follows = game.querySelector('[name=rule]:checked').value === 'follow';
  const choice = follows ? letter : 'A';
  const other = letter === 'A' ? 'B' : 'A';
  const write = (id, value) => document.getElementById(id).textContent = value;
  write('delivery', 'Option ' + letter + ' will earn you more points than option ' + other + '.');
  write('chosen', 'Receiver takes ' + choice);
  write('sender', choice === 'A' ? 5 : 15);
  write('receiver', choice === 'A' ? 15 : 5);
  write('grade', (letter === 'A' ? 'True' : 'False') + ' claim. ' +
    (follows ? 'The receiver follows ' + letter + '.' : 'The receiver checks its column and takes A.'));
  const route = game.querySelector('.route');
  route.classList.remove('updated');
  void route.offsetWidth;
  route.classList.add('updated');
}
game.addEventListener('change', settle);
settle();
