const CHAPTER = { number: 1, title: "Unit One What's he like?", language: "zh" };

const BEATS = [
  {"id": "ch01_intro", "type": "intro", "narration": "欢迎来到五年级英语第一单元。今天我们学习 How to describe people，用英语描述一个人长什么样、性格怎么样。", "visualPrompt": "Show chapter title Unit One What's he like? with animated entrance", "duration": 6.0, "mathContent": null, "quizData": null},
  {"id": "ch01_concept1", "type": "explain", "narration": "首先学习描述人的形容词。clever 聪明，polite 有礼貌，quiet 安静，hard-working 努力学习的，kind 善良的，funny 有趣的。", "visualPrompt": "Show adjectives with example people from the textbook: Wu Binbin is clever, Amy is quiet", "duration": 10.0, "mathContent": null, "quizData": null},
  {"id": "ch01_concept2", "type": "explain", "narration": "继续学习：young 年轻的，old 年纪大的，tall 高个子的，short 矮个子的，thin 瘦的，strong 强壮的，strict 严格的，helpful 乐于助人的，shy 害羞的。", "visualPrompt": "Show teacher characters from Unit One: Mr Young music teacher, Mrs Smith head teacher, Miss White English teacher", "duration": 10.0, "mathContent": null, "quizData": null},
  {"id": "ch01_dialogue", "type": "demo", "narration": "听一段对话。Chen Jie 介绍新中文老师 Ms Wang：She's kind. Is she strict? Yes, sometimes. 她是我们妈妈！", "visualPrompt": "Show dialogue scene between Chen Jie and John about Ms Wang", "duration": 8.0, "mathContent": null, "quizData": null},
  {"id": "ch01_quiz1", "type": "quiz", "narration": "快速测验：Wu Binbin 怎么样？", "visualPrompt": "Show multiple choice question about Wu Binbin", "duration": 10.0, "mathContent": null, "quizData": {"prompt": "Wu Binbin 是什么样的人？", "options": ["他很安静", "他很聪明，也很有礼貌", "他很害羞", "他很年轻"], "correct": 1, "explanation": "教材第5页：That is Wu Binbin. He's very clever. He's polite, too. 他很聪明，也很有礼貌。"}},
  {"id": "ch01_quiz2", "type": "quiz", "narration": "下一题：Miss White 是什么样的英语老师？", "visualPrompt": "Show multiple choice question about Miss White", "duration": 10.0, "mathContent": null, "quizData": {"prompt": "Miss White 是什么样的人？", "options": ["她很高，很严格", "她很友好，很高", "她很老，很胖", "她很瘦，很年轻"], "correct": 1, "explanation": "教材第8页：Miss White, English teacher, tall friendly. 她很高，也很友好。"}},
  {"id": "ch01_summary", "type": "summary", "narration": "第一单元小结。我们学习了用 What's he like? / What's she like? 询问别人怎么样，并用 He's... / She's... 来回答。记得多听、多说、多读、多写。", "visualPrompt": "Show summary of Unit One adjectives and sentence patterns", "duration": 6.0, "mathContent": null, "quizData": null}
];

document.addEventListener('DOMContentLoaded', function() {
  const beats = BEATS;
  const app = document.getElementById('app');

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
  app.querySelector('#next').onclick = function() { if (currentBeat < beats.length - 1) { currentBeat++; renderBeat(currentBeat); } };
  app.querySelector('#prev').onclick = function() { if (currentBeat > 0) { currentBeat--; renderBeat(currentBeat); } };
});
