# 续语传心 · Xuyu

写下来，念出来，随时打断重说 —— 为说不出口的那一刻准备的声音。
一个双语（中文 / English）辅助沟通原型：纯前端 Next.js 静态导出，无服务端依赖、无密钥。

- 线上版本：https://xuyu-voice-ss4l4jfsras.qoder.zone
- 技术栈：Next.js 16（App Router，`output: "export"`）+ React 19 + TypeScript，样式为手写 CSS（`app/globals.css` / `theme-lingfeng.css` / `theme-paper.css`），动效 `motion`，图标 `lucide-react`
- 语音：Web Speech（本地语音引擎）+ 可选云端转写；草稿与录音只在浏览器里，不上传

## 目录

| 目录 | 是什么 |
| --- | --- |
| `source/` | 完整 Next.js 工程源码（TypeScript，可直接 `npm install && npm run build`）。快照日期 2026-11-26。 |
| `build/` | 线上部署产物（2026-11-28 最新版）完整镜像，任意静态托管可直接跑，无需构建。 |
| `build-deobf/` | 上面对应的 JS/CSS 反混淆（beautify）版本，用于读最新一版线上逻辑。线上没有 sourcemap，这是最接近源码的形式。 |
| `materials/promo/` | 中文宣传片：成片 mp4、制作工程 zip（含分镜、配音分轨、截图）、脚本。 |
| `materials/qa/` | 验收与取证脚本（Playwright 探针、TTS 回归、动作/静帧检测）、取证截图与浏览器采集记录。 |

## 跑起来

线上产物（最快）：

```bash
cd build
python -m http.server 8080
# 打开 http://localhost:8080     落地页
# 打开 http://localhost:8080/speak/   说话界面
```

源码开发：

```bash
cd source
npm install
npm run dev        # http://localhost:3000
npm run build      # 静态导出到 source/out
```

## 两处版本差异

`source/` 是 2026-11-26 的 GitHub 快照；`build/` 是 2026-11-28 线上最新版。最新版相对源码多了：

- `intro/xuyu-zh.mp4` + `.webp` + `.vtt`（首页中文字幕短片区，替换了旧的 `public/demo/walkthrough.mp4`）
- `images/wind-paper.svg`（风纸装饰）、`opengraph-image` 等元信息
- 部分文案与动效调整（详见 `build-deobf/`）

要拿最新一版的源码，请以 `build-deobf/` 为准回填到 `source/`。

## 出处

结构沿用 MIT 原作 SecondVoice（`le3334515-tech/SecondVoice`），中文双语版与视觉系统由此而来。
聆风三客 出品。
