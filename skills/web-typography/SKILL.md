---
name: web-typography
description: "用于设计或审查网页、文档阅读器、双语文章、产品界面的字体、阅读栏宽、行高、字距、排版层级及响应式断行。Use when implementing or refining web typography, mixed-script text, reading layouts, type scales, or font performance."
---

# 网页字体与排版

以内容、语言和阅读任务为中心。不要从字号、装饰或某个字体名字开始；先判断读者是在持续阅读、快速浏览还是操作界面。以下是可迭代的设计与检查流程，不是要求所有项目照用同一套数值。

参考与学习来源：[Cuvii · 字体排版](https://cuvii.dev/notes/zh/typography/)。本 Skill 是独立整理的实践规范，示例参数是可按项目调整的起点。

## 1. 先测现状，再建立文字角色

- 采样首页、最长标题、典型长文、列表、表格、代码和中英混排；至少比较桌面、手机、浅色及深色。
- 先确定正文与辅助信息的阅读优先级；同级元素使用一致的字号、字重、颜色和间距。用间距组织内容：标题到其说明近，章节间远。只有确实需要划分、操作或定位时再加边线。
- 把参数收敛到有语义的 tokens，例如正文、英文辅文、正文标题、页面标题、小标题、日期、页边距和阅读栏宽。UI 密度高可以用 12/13/14/15/16px 细分角色，长文无需每隔一像素建立一档。
- 先看缩略图或远距离整体层级，再看实际字形。不要让每项同时依靠大字号、粗体、颜色和色块突出。

## 2. 阅读栏宽、行高和段落节奏

- 中文长文先以约 35–42 个汉字/行试排；英文长文以约 50–75 个实际字符/行试排。实际字符数与字体有关，`ch` 是数字 0 的宽度，不是英文字母平均宽度；`ic` 是 CJK 字符度量。可用 `em`/像素作为回退，再用 `ic` 或 `ch` 做比例约束。
- 行越长或段落越密，要适度增大行高，避免读者回行时串行。长文中文可从 17–18px、1.75–1.9 倍行高，英文从 16–17px、1.6–1.75 倍起步；根据真实字号和字体观察调整，而非固定行高。标题应较紧凑，通常 1.2–1.4 倍。
- 标题与下方内容成组，标题前的空白显著大于标题后；同一组的辅助文案用较小间隔。双语逐段对照应使译文与对应原文之间的距离小于相邻组之间的距离。正文为主要阅读层，原文为清晰、仍可阅读的次层。
- 页边距随屏宽变化。桌面正文不占满宽屏；手机让正文使用可用宽度并保持合适边距。图片、复杂代码与表格可占更宽空间，但只让必要的代码/表格容器横向滚动，不让整页溢出。

## 3. 选择、搭配、校准字体

- 优先按真实内容和实际字号评估字体。UI 文字优先清晰的系统无衬线字体或有产品适配需求时选 Web 字体；长文可选衬线或无衬线，但正文和导航不必使用同一字体。代码用等宽字体；普通数字列用 `font-variant-numeric: tabular-nums`，不要为了数字使用全局等宽。
- 字体的 CSS 字号不是可见字形高度。比较大小写、汉字与拉丁字母实际大小、基线与笔画浓淡；尤其检查 `I/l/1`、`rn/m`、数字、标点、代码。
- 英文搭配中文时先测试字体自带西文字形；若用独立西文字体，根据实际视觉大小调整，不硬套同一个字号。行内代码建议比正文略小（例如约 0.85–0.92em），兼顾可辨识性，不影响行高。
- 字距用来微调视觉密度而非修补错误栏宽。中文正文优先自然字距；拉丁大标题可轻微负字距，小字号大写标签可轻微增大。不要对整页粗暴应用同一 tracking，也不要为了视觉效果关闭字体默认 kerning。若字重有可变轴才选择 450 等中间档；没有就用实际存在的字重。
- 通过栏宽、行高、字距及字重调节整体阅读浓淡，最后才考虑调色。辅助文字不能淡到不可读；不要把系统抗锯齿设置当成跨平台字体重量保证。

## 4. 多语言断行与语义

- 让浏览器自然重排可变内容；长文默认左对齐，不强制拉伸词距。短标题可用 `text-wrap: balance`，正文可渐进增强 `text-wrap: pretty`；不要承诺所有浏览器使用相同断行算法。
- 对精确固定的展示标题按语义分行；在窄屏上仍允许自然换行。少量数字与单位、短键名可用不换行空格或局部 nowrap，避免整段 nowrap、无语义的硬换行、全局 `word-break: break-all`。
- 给页面和确定的英文段落设置适当 `lang`，保留语义化标题、段落、引文、列表和表格。中文自然断行可用 `line-break: strict`；长 URL 和代码按容器单独溢出处理。不能根据视觉目标改写用户原文。
- 中英和数字的间距使用已有排版内容或 `text-autospace` 的渐进增强，避免重复插入空格或修改数据库/Markdown 字符。固定文案的标点视觉居中可个别校准，不对动态列表套用补偿规则。

## 5. 字体加载与可访问性

- 系统字栈是稳妥的性能起点；可变 Web 字体适合需要多字重且确有收益的项目。使用字体前确认分发许可、字形覆盖、实际文件大小及加载路径。
- 若加载 Web 字体，测 fallback 与最终字体的换行差异、FOUT/FOIT 和布局偏移；必要时用匹配度量的 fallback、`font-display` 及 `size-adjust`、`ascent-override`、`descent-override`。特性支持不齐时应有正常回退。
- 中文 Web 字体体积可能很大：固定页面可做子集，动态内容可使用按 `unicode-range` 分片的发行版本；优先不阻塞正文，不为单个界面字符下载整套大字体。
- 验证 200% 缩放、键盘操作、触摸目标、浅色/深色对比度、CJK 与 Latin 混排、超长标题及无外部字体时的效果。不要使用固定高度裁断字符、截断文章或阻碍放大。

## 实施示例：面向长文的自适应排版

以下是独立 CSS 起点，按项目现有标识符和字体修改，避免机械复制：

```css
:root {
  --ui-text: system-ui, "PingFang SC", "Microsoft YaHei", sans-serif;
  --long-text: "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
  --latin-text: Georgia, Cambria, serif;
  --read-size: 1.125rem;
}
.prose {
  font: 400 var(--read-size)/1.84 var(--long-text);
  max-inline-size: 40em;
  max-inline-size: 40ic;
  min-inline-size: 0;
  line-break: strict;
  text-align: start;
  overflow-wrap: break-word;
}
.prose h2 { font: 600 1.45em/1.4 var(--ui-text); margin: 1.8em 0 .5em; }
.prose p { margin-block: 0 1.25em; text-wrap: pretty; }
.prose h2, .prose h3 { text-wrap: balance; }
.prose .translation[lang="en"] {
  font: 400 .95em/1.7 var(--latin-text);
  max-inline-size: 68ch;
  margin-block: .35em 1.5em;
}
.prose code { font-size: .88em; }
.prose pre, .table-scroll { max-inline-size: 100%; overflow-x: auto; }
@supports (text-autospace: normal) {
  .prose { text-autospace: normal; }
}
@media (max-width: 600px) {
  :root { --read-size: 1.0625rem; }
}
```

## 交付检查

1. 先记录原有版面的问题和参数，再给出少量体现效果的改动。
2. 用真实长标题、长段落、数字单位、中文英文连续出现、代码与表格测试；对比宽屏及手机上的行宽、行高、混排、层级和视线连续性。
3. 测试内容更新、深浅主题、禁用网络字体、放大阅读、键盘焦点与目录跳转。确认没有移除文章、导航、链接、版本切换。
4. 使用实际构建/渲染证明结论；没有运行浏览器时明确说明，不能把构建成功当作视觉检验通过。

延伸资料：[W3C 中文排版需求](https://www.w3.org/TR/clreq/)、[CSS Text Level 4](https://drafts.csswg.org/css-text-4/)、[MDN text-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/text-wrap)、[MDN font-display](https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display)。
