// 在对应栏目数组中添加日志。日期使用 YYYY-MM-DD。
const journals = {
  finance: {
    name: "金融学习", label: "FINANCE JOURNAL", symbol: "∑",
    intro: "记录金融知识、市场观察与研究思考。",
    topics: "金融基础 · 宏观经济 · 投资研究 · 风险管理",
    posts: [{
      date: "2026-12-26", category: "学习记录", title: "第一篇学习日志",
      summary: "建立学习日志的起点，记录目标、过程与收获。",
      body: ["今天搭建了自己的学习日志网站。接下来，我会在这里记录学习中的问题、尝试和收获。", "每篇笔记尽量回答三个问题：今天学了什么？遇到了什么问题？下一步准备做什么？", "从小处开始，保持持续记录。"]
    }]
  },
  agents: {
    name: "AI Agent 学习开发", label: "AI AGENT JOURNAL", symbol: "{ }",
    intro: "记录智能体的学习、开发与实验过程。",
    topics: "模型与工具调用 · 工作流 · 评估 · 项目实践",
    posts: []
  }
};
const section = document.body.dataset.section;
const journal = journals[section];
const app = document.querySelector("#app");
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
app.innerHTML = `
<header><a class="brand" href="index.html">📗 学而记</a>
<nav aria-label="学习栏目">
<a href="index.html" ${section === "finance" ? 'aria-current="page"' : ""}>金融学习</a>
<a href="ai-agent.html" ${section === "agents" ? 'aria-current="page"' : ""}>AI Agent 学习开发</a>
</nav></header>
<main>
<section class="hero"><div><div class="eyebrow">${journal.label}</div><h1>${journal.name}</h1><p>${journal.intro}</p></div><div class="symbol" aria-hidden="true">${journal.symbol}</div></section>
<section><div class="eyebrow">THE JOURNAL</div><h2>学习日志</h2>
<div class="tools"><input id="search" type="search" placeholder="搜索日志…" aria-label="搜索日志"><div id="filters"></div></div>
<div id="cards" class="cards"></div><p id="empty" hidden></p></section>
<section class="about"><div class="eyebrow">TOPICS</div><h2>学习主题</h2><p>${journal.topics}</p></section>
</main><footer>学而记 · Pengfei's Learning Journal · <a href="https://github.com/lpengf/">GitHub</a></footer>
<dialog id="reader"><button id="close" aria-label="关闭">×</button><article id="article"></article></dialog>`;
const cards = document.querySelector("#cards");
const reader = document.querySelector("#reader");
const search = document.querySelector("#search");
const filters = document.querySelector("#filters");
let category = "全部";
function render() {
  cards.replaceChildren();
  filters.replaceChildren();
  ["全部", ...new Set(journal.posts.map(p => p.category))].forEach(c => {
    const b = el("button", c, c === category ? "active" : "");
    b.setAttribute("aria-pressed", String(c === category));
    b.onclick = () => { category = c; render(); };
    filters.append(b);
  });
  const q = search.value.trim().toLowerCase();
  const list = [...journal.posts].sort((a,b) => b.date.localeCompare(a.date)).filter(p =>
    (category === "全部" || category === p.category) &&
    [p.title,p.summary,p.category,...p.body].join(" ").toLowerCase().includes(q));
  list.forEach(p => {
    const card = el("button", "", "card");
    card.append(el("div", p.date + " · " + p.category, "meta"), el("h3", p.title), el("p", p.summary), el("span", "阅读全文 ↗", "read"));
    card.onclick = () => {
      const article = document.querySelector("#article");
      article.replaceChildren(el("p", p.date + " · " + p.category, "meta"), el("h2", p.title));
      p.body.forEach(t => article.append(el("p", t)));
      reader.showModal();
    };
    cards.append(card);
  });
  const empty = document.querySelector("#empty");
  empty.hidden = !!list.length;
  empty.textContent = journal.posts.length ? "没有找到匹配的日志。" : "还没有日志，开始记录第一篇学习笔记吧。";
}
search.oninput = render;
document.querySelector("#close").onclick = () => reader.close();
render();
