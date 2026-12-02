// Papermorph Player Engine
export async function initPlayer(config) {
  const app = document.getElementById('app');
  const chapterData = app.dataset.chapter ? JSON.parse(app.dataset.chapter) : config;
  const style = app.dataset.style ? JSON.parse(app.dataset.style) : config.style || {};
  const beats = config.beats || [];
  
  app.innerHTML = '<div class="player-container">' +
    '<div class="progress-bar"><div class="progress"></div></div>' +
    '<div class="beat-content"></div>' +
    '<div class="controls">' +
    '<button id="prev">上一节</button>' +
    '<button id="next">下一节</button>' +
    '</div></div>';
  
  let currentBeat = 0;
  const contentEl = app.querySelector('.beat-content');
  
  function renderBeat(idx) {
    if (idx >= beats.length) return;
    const beat = beats[idx];
    app.querySelector('.progress').style.width = ((idx + 1) / beats.length * 100) + '%';
    contentEl.innerHTML = '<div class="beat-type">' + beat.type + '</div>' +
      '<div class="beat-narration">' + beat.narration + '</div>';
  }
  
  renderBeat(currentBeat);
  app.querySelector('#next').onclick = () => { if (currentBeat < beats.length - 1) { currentBeat++; renderBeat(currentBeat); } };
  app.querySelector('#prev').onclick = () => { if (currentBeat > 0) { currentBeat--; renderBeat(currentBeat); } };
}
