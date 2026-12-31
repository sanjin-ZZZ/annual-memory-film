# AI 年度记忆电影导演

一个中文 AI Skill，陪你从照片、日记、聊天或项目记录里找到一个真实故事，把它做成一部能逐版审看的短片。

**先从这句话开始。**

> 请用 $annual-memory-film 帮我回顾这一年。只看我指定的材料，先找出两个值得讲的故事，给我看依据和第一镜怎么拍。先别写完整旁白，也别花钱。

只有一段语音、一张照片，或者已经剪了一半，都可以从现有进度开始。

## 怎么用

1. [下载 Skill 压缩包](https://github.com/sanjin-ZZZ/annual-memory-film/releases/latest/download/annual-memory-film.zip)，解压后找到直接包含 `SKILL.md` 的 `annual-memory-film` 文件夹。如果从 **Code → Download ZIP** 下载源码，请将 `annual-memory-film-main` 改名为 `annual-memory-film`。
2. 使用 Codex 时，将整个文件夹放到个人技能目录 `~/.codex/skills/` 下，检查文件位置是 `~/.codex/skills/annual-memory-film/SKILL.md`。如果已有同名版本，先保留自己的修改。重新打开 Codex，开新对话并输入上面的提示词。
3. 其他工具若支持本地 Skill，按其说明导入整个目录。也可以直接阅读[八步制作流程](SKILL.md)，按步骤与 AI 协作。

## 制作时会看到什么

| 阶段 | 你来决定 |
|---|---|
| 收集记忆 → 选择故事 | 哪些资料能用，哪一个细节值得拍 |
| 检查环境 → 先听声音 | 用自己的录音还是授权配音，闭着眼能不能听懂故事 |
| 动态草图 → 3D 粗片 | 镜头是否跟得上声音，哪一秒需要改 |
| 选择渲染方式 → 后期交付 | 本机或云端的时间和费用，成片是否可以交付 |

用同一个离线导演台查看**版本、画面、文字、人声、配乐、环境声**。点台词回听，按时间批注，切换版本对比。可以把意见带回原对话。详见[导演台说明](references/director.md)和[独立审片方法](references/story-and-review.md)。

## 先玩 12 秒

只读制作流程不需要装工具。要试导演台，请准备 Python 3.11+、FFmpeg 和 FFprobe，在解压后的文件夹打开终端，运行以下两行。

```sh
python3 scripts/check_setup.py
python3 scripts/demo.py ../film-demo
```

在旁边新建的 `film-demo` 文件夹里打开 `导演台.html`。这是用本机 FFmpeg 生成的静音测试画面，需要 AAC 和 libx264 编码器。想换自己的录音，可从[示例清单](assets/director/project.example.json)开始。

## 使用边界

- 这个包提供制作指引、项目清单和本地审片工具。视频制作需要能操作文件和制作工具的 AI 或创作者。3D 方案另需 Blender 等工具。包内不附模型、付费服务、原片、音乐或声音授权。
- 导演台页面离线运行。AI 对话、外部配音、独立评审或云端渲染有各自的数据处理方式和费用，启用前确认会发送什么。用单独的影片目录保存原件、导出网页和审片记录，别把私人材料放进公开仓库。
- 仅使用自己有权处理和公开的资料。不要把密钥、私人对话、未获同意的人脸或声音随作品发布。
