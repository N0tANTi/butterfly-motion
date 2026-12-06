# 蝴蝶

一滴水落下，波纹抵达蝶翼。蝴蝶振翅，散成光点，再从光点中聚拢。它飞走后，镜头留在水面上。

[**下载完整版 MP4**](https://github.com/N0tANTi/butterfly-motion/releases/download/v1.0.0/butterfly-full.mp4) · [查看三版成片](https://github.com/N0tANTi/butterfly-motion/releases/tag/v1.0.0) · [镜头一览](docs/images/full.jpg)

![完整版第 9.7 秒，蓝色蝶翼展开，水中映出暖金色背面](docs/images/hero.jpg)

**34.67 秒 · 1920 × 1080 · 60 fps · 立体声**

建议打开声音看第 16–19 秒。蝴蝶散开时鼓声停下，展翅、转亮和鼓点回归发生在同一帧。

## 制作记录

- [从参考片到完整版](docs/制作过程.md)　创作取舍、三版对照、镜头时间表和修改记录。
- [技术栈与实现](docs/技术实现.md)　从一次振翅跟到翅尖、反光、水纹和低音，再看如何输出一帧。
- [运行、修改与验收](docs/渲染与验收.md)　环境、命令、参数、故障排查和文件校验。

## 版本

| 成片 | 时长 | 画面与结尾 | 源码 |
|---|---:|---|---|
| [完整版](https://github.com/N0tANTi/butterfly-motion/releases/download/v1.0.0/butterfly-full.mp4) | 34.67 秒 | 三维微距。水滴开场，飞离水面后淡出 | [src](src/) |
| [第二版](https://github.com/N0tANTi/butterfly-motion/releases/download/v1.0.0/butterfly-v2.mp4) | 21.33 秒 | 三维微距。画面和配乐均按循环编排 | [archive/v2](archive/v2/) |
| [第一版](https://github.com/N0tANTi/butterfly-motion/releases/download/v1.0.0/butterfly-v1.mp4) | 24 秒 | 平面图案。眼睛变成蝶翼眼纹，再回到眼睛 | [archive/v1](archive/v1/) |

`v1.0.0` 是三版一起归档的 Git 标签。MP4 放在私有 Release 附件里，克隆仓库只下载源码、图案和剧照。下载附件需要仓库读取权限。

## 快速渲染

完整版使用 Python、ModernGL、GLSL、NumPy、SciPy、Pillow 和 FFmpeg。模型、材质、配乐和音效都由代码生成。无需 Imagegen、外部素材或 API 密钥。

在 Windows PowerShell 中进入仓库根目录。使用 Python 3.13，确认显卡驱动支持 OpenGL 3.3，且能运行 `ffmpeg` 和 `ffprobe`。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r src/requirements.txt
.\.venv\Scripts\python src/film.py --test
.\.venv\Scripts\python src/film.py
.\.venv\Scripts\python tools/verify.py "src/蝴蝶-完整版.mp4"
```

先看 `src/test.jpg`，再看 `src/蝴蝶-完整版.mp4`。渲染会覆盖同名输出。没有 NVIDIA 编码器时，给渲染命令加 `--cpu`，画面仍由 OpenGL 绘制。
