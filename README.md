# 学而记

个人学习日志站点。使用 Python 标准库生成静态页面，浏览器无需安装依赖。

## 目录

    docs/
      finance/
        fundamentals/    金融基础
        macro/           宏观经济
        markets/         市场研究
        risk/            风险管理
      agents/
        basics/          模型与工具
        workflows/      工作流
        evaluation/     评估测试
        projects/       项目实践
    config/site.json     栏目、分类和功能开关
    features/            功能页面的描述和 HTML
    templates/           页面公共模板
    assets/              样式和浏览器交互
    scripts/build.py     静态站点生成脚本
    tests/               构建与链接检查
    site/                生成的网站，勿直接编辑
    .github/workflows/   手动发布到 GitHub Pages
    legacy/              原版页面备份

## 本地预览

    python3 scripts/build.py
    python3 -m http.server 8000 --directory site

访问 http://localhost:8000/ 。金融学习在首页，AI Agent 页面在 /ai-agent.html。

## 添加学习文档

在 docs/ 对应分类目录创建 Markdown 文件，例如 docs/agents/workflows/tool-routing.md 。也可以复制同目录下的 _template.md 后改名。

    ---
    title: 工具调用工作流
    date: 2026-12-26
    summary: 记录一次工具调用实验。
    ---
    ## 目标

    描述问题和预期结果。

    ## 过程

    - 记录输入
    - 记录输出

    ## 收获

    记录观察与下一步。

元数据每行使用一个 键: 值，日期使用 YYYY-MM-DD。支持标题、段落、无序列表、代码块、行内代码、粗体和 HTTP(S) 链接。文件名以 _ 开头时不会发布。文件名使用小写英文、数字和连字符。

修改文档后重新运行构建。页面自动生成文章地址、分类筛选和搜索。新增分类时，在 config/site.json 对应栏目的 categories 中登记目录名和显示名称。

## 功能管理

config/site.json 的每个栏目有独立的 features 列表。移除功能名即可从生成站点中停用该功能。当前提供

- compound 复利计算器，使用固定年收益率计算学习示例。
- checklist Agent 实验检查清单，勾选状态保存在当前浏览器。

添加功能时，在 features/ 新建同名的 JSON 描述文件和 HTML 片段。JSON 包含 title 和 description，HTML 片段包含功能界面。需要交互时，在 assets/site.js 中添加处理逻辑，再将功能名加入对应栏目的列表。功能 HTML 是项目维护者编写的可信代码。

## 验证和发布

    python3 -m unittest discover -s tests

构建会更新 site/。提交文档、配置、脚本及生成的文件后，在仓库 Settings → Pages → Build and deployment 中将 Source 设为 GitHub Actions，再在 Actions 中运行 Publish learning journal。工作流会重新构建并部署。

根目录的 index.html 和 ai-agent.html 提供兼容跳转，便于仍使用 main 根目录作为 Pages 来源时访问生成站点。推送到 main 会自动触发工作流，也可以手动运行。
