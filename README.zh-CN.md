<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/film-zh-dark.svg"><img src="docs/film-zh-light.svg" width="880" alt="blankling：对 AI 说一句话，应用里干巴巴的 No data 就变成会动的小场景，配一句人话和一个真能点的按钮。没搜到、加载中、出错、断网、404、全部做完，都是同一个小角色，颜色跟着应用走"></picture></p>

<p align="center"><b>我解决了 AI 做的应用里，空白页面只有一行 “No data” 的问题。</b>每一处都换成会动的小场景，直接改进你的代码。<br><a href="README.md">English</a> · 中文</p>

对你的 AI 编程工具说一句话。它会找出 React、Vue、Svelte 或普通网页应用里的空白页面，给每一处画一个小场景，再配上一句人话和一个真能点的按钮。

## 开始用

**1.** 在你的应用文件夹里运行这一行，在列表里选你用的 AI：

```bash
npx skills add chen256843-arch/blankling
```

**2.** 在同一个文件夹里打开你的 AI，对它说：

> 把空白页面填上。

做完它会告诉你：哪些页面有了小场景，哪些没动。如果它说不知道这个技能，关掉重开一次。

只需要 Python 3.9 或更新的版本。电脑上有 Chrome、Chromium 或 Edge 的话，AI 还能自己看一眼效果。

<details><summary>别的安装方法</summary>

**Claude Code 插件**

```
/plugin marketplace add chen256843-arch/blankling
/plugin install blankling@blankling
```

**没有 Node，或者你的 AI 不支持技能？** 直接对它说：

> 下载 https://github.com/chen256843-arch/blankling ，把里面的 `skills/blankling` 文件夹复制到这里的 `.agents/skills/blankling`，然后照着里面的 `SKILL.md` 把空白页面填上。

**想在所有项目里都能用**：在第一行命令后面加 `-g`。

</details>

## 七种页面

一张白纸活了过来，折起来的那个角就是它的耳朵：没事的时候竖着，出错了就耷拉下来。

<table>
<tr>
<td align="center"><img src="docs/scenes/empty.svg" width="200" alt="它往空锅里看，飞出一只小蛾子，然后朝你挥手"><br><b>还没有内容</b></td>
<td align="center"><img src="docs/scenes/search.svg" width="200" alt="它举着放大镜左看右看，一只眼睛变得特别大"><br><b>没搜到</b></td>
<td align="center"><img src="docs/scenes/loading.svg" width="200" alt="它头上顶着锅往前走"><br><b>加载中</b></td>
<td align="center"><img src="docs/scenes/error.svg" width="200" alt="锅在冒烟，它耳朵耷拉着，头上贴着创可贴"><br><b>出错了</b></td>
</tr>
<tr>
<td align="center"><img src="docs/scenes/offline.svg" width="200" alt="它拿着插头，可是线短了一点点，够不到插座"><br><b>断网</b></td>
<td align="center"><img src="docs/scenes/notfound.svg" width="200" alt="它从地上的洞里探出头，旁边立着 404 的牌子"><br><b>404</b></td>
<td align="center"><img src="docs/scenes/done.svg" width="200" alt="它坐在锅旁边喝茶"><br><b>全部做完</b></td>
<td align="center">从头到尾，<br>都是同一个小家伙。</td>
</tr>
</table>

## 颜色、圆角、道具，都跟着你的应用走

<table>
<tr>
<td align="center"><img src="docs/scenes/look-music.svg" width="200" alt="紫色，圆滚滚，拿着耳机"><br>音乐，大圆角</td>
<td align="center"><img src="docs/scenes/look-money.svg" width="200" alt="琥珀色，瘦瘦的，旁边是硬币"><br>记账，小圆角</td>
<td align="center"><img src="docs/scenes/look-habits.svg" width="200" alt="青绿色，旁边是盆栽"><br>习惯</td>
</tr>
<tr>
<td align="center"><img src="docs/scenes/look-photos.svg" width="200" alt="红色，旁边是相机"><br>照片</td>
<td align="center"><img src="docs/scenes/look-code.svg" width="200" alt="灰色，旁边是终端"><br>代码，黑白风格</td>
<td align="center"><img src="docs/scenes/look-chat.svg" width="200" alt="蓝色，旁边是对话气泡"><br>聊天</td>
</tr>
</table>

这些都是脚本从你的代码里读出来的：按钮的颜色、卡片的圆角、应用是做什么的。它能拿的东西有 27 种。想换？说一句“换成杯子”就行。

## 和别的项目有什么不同

blankling 只做一件小事，但从头做到尾：读整个项目，找出空白页面，用画好的小角色填上。

| | 是什么 | 适合 |
|---|---|---|
| **blankling** | 一个会找空白页面的脚本，加七个场景，同一个角色，颜色跟着你的应用 | 别的都做好了，就差这些页面的应用 |
| [Ostraca](https://github.com/ahmedamr-r/ostraca) | 一个画图引擎：你说一样东西，它画成蓝图风格的小建筑，状态变了画面跟着变 | 想画自己的东西，还要跟着进度变 |
| [scenic](https://github.com/egebilge/scenic) | 给整个产品定画风：页脚、首屏、空状态、404 都是同一种绘画风格 | 官网和有自己世界观的品牌 |
| [Spotkit](https://github.com/Devesh-Shirsath/spotkit) | 按功能描述画抽象的产品插图 | 讲解功能 |
| [ui-states](https://github.com/mrigankad/ui-states) | 检查页面缺哪些状态，写出要求 | 先管行为，不要图 |

<sub>根据各项目自己的说明整理，2026 年 12 月。</sub>

这里不是让 AI 现画。场景都是画好的模板，脚本只负责填颜色、体型和道具，所以用哪个 AI 出来的都一样。想要自己独有的画风，可以用上面别的项目。

## 你的项目里会多出什么

- **每种页面一个小文件**，3 到 6 KB，写法跟着你的项目：`.tsx`、`.jsx`、`.vue`、`.svelte`，或者普通的 `.svg`。不装任何依赖。
- **深色浅色用同一个文件。** 颜色挑的是两边都好看的，不用设置。
- **不吵。** 动作又慢又小，一分半钟之后大家就坐下歇着，也省电。只有“加载中”会一直动。
- **电脑开了“减少动态效果”的人**，看到的是一张完整的静止画面。
- **文字是真的文字**，就放在图旁边，可以翻译，读屏软件也读得出来。

## 它会检查自己做的东西

AI 改完代码后，脚本会再看一遍，说清楚哪里不对、怎么改：

```
1 problem:
  x src/App.jsx:18: the button "Clear search" does nothing
    fix: connect it to what the app already does, or take it out
```

它能查出：画了却没用上的场景、缺按钮、“Error 500” 这种没人看得懂的话、小屏手机上放不下的字。最后把所有页面拍成一张图：浅色、深色、静止各一份。骨架屏、按钮和表单它不会去动。

## 在哪些项目上试过

三个开源应用，都不是为它准备的。每个应用交给一个没见过这个项目的 AI（Claude Haiku），只说上面那一句话：

| | 场景 | 看到什么程度 |
|---|---|---|
| React 菜谱应用 | 5 处，其中 404 页是原来没有、它补上的 | 代码编译通过，没有启动应用 |
| Vue 习惯打卡 | 2 处 | 代码编译通过，没有启动应用 |
| 普通网页的记账页 | 5 处 | 在 Chrome 里打开过，新按钮全部点过 |

上面的 React 和 Vue 应用到现在也没有启动过。为了看组件真的跑起来，另外自己写了三个很小的应用（React、Vue、Svelte 5 各一个，用 Vite 打包），由脚本在 Chrome 里打开、点了一遍：加载、出错、空白、没搜到四个场景都会动，按钮都有反应，打开「减少动态效果」后全部静止。

0.1.1 又请了两个没见过这个项目的 AI（Claude Haiku），各自对同一个自己写的领养狗狗小应用（React）说同一句话。两次都一口气做完，分别是 8 处和 9 处，再由脚本在 Chrome 里点了按钮。第一个漏了一处：一只狗都没有的时候，页面却说“没有这个品种的狗”。现在扫描会指出来，第二个就做对了。

那几个 AI 做错的地方，都已经改进脚本。生成的组件也过了 React、Vue、Svelte 4、Svelte 5 的真实编译器。**还没试过的**：在浏览器里跑 Svelte 4 和 SvelteKit、Next.js、Nuxt，以及 Claude 以外的 AI。

## 它做不到的

- React Native：没有 CSS，图动不起来。
- Angular、Solid、Astro 等：给的是普通 `.svg` 文件，由 AI 放进去。
- 它是一行一行读代码的。文字来自服务器或翻译文件的页面可能会漏，所以说明里要求 AI 自己再找一遍。

## 想改一改

对 AI 说一句就行：“给它换个杯子”，或者“改成紫色”。

也可以自己在应用文件夹里运行。装的时候选了 Claude Code，技能就在 `.claude/skills` 里；其他 AI 大多在 `.agents/skills` 里。Windows 上写 `python`。

```bash
python3 .claude/skills/blankling/scripts/blankling.py draw empty error --prop cup --colour "#8B5CF6"
```

同一个项目里的场景会一起换，小家伙到哪里都长一个样。

MIT 许可证。最上面的短片是用 [followshot](https://github.com/chen256843-arch/followshot) 做的。
