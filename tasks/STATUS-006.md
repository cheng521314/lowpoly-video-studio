# TASK-006 合成链验证回执

## CP1 · 5 秒字幕预览

git pull --ff-only 已将 main 从 9780ebf 快进至 80383f4。已读取 AGENTS.md、TASK-006 与 TASK-003 的抽帧路径记录。本机 PATH 未找到 ffmpeg 和 ffprobe，按文档使用 D:/ffmpeg/bin 下的现有程序。

```powershell
python tools/compose.py --video renders/local/testclip-15s.mp4 --wav E:/aiWork/tts/test-output/line01.wav E:/aiWork/tts/test-output/line02.wav E:/aiWork/tts/test-output/line03.wav --text '一千多年前，钓鱼城下，蒙古大汗蒙哥亲自督战，他没想到，一座山城会成为他最后的战场。' '为什么砖头会突然变大？因为英国人开始按块收税了。' '这个机关只要有人踩上去，就会发出像夜莺一样的叫声。' --output renders/local/compose-test.mp4 --preview-seconds 5
```

ffprobe 测得原视频 15.000 秒，三句 WAV 分别为 6.960、3.920、3.840 秒。加两个 0.250 秒句间停顿后为 15.220 秒。5 秒预览截取时间轴的前 5 秒，音频与画面均为 5.000 秒，画面 540×960。FFmpeg 编码实测 0.688 秒，日志自动识别三路输入为单声道。预览输出到 renders/local/compose-test.mp4。

首句 36 个计时字，按 0.193333 秒/字匀速显示，标点随前字出现。字幕用微软雅黑粗体、白字、3 像素黑描边，ASS 字号 30，字幕块中心设在 (270, 826)，约为画面高度 86%。首句在「督战，」后断行，并水平收窄至 74% 以保留边距和字号高度。

使用 D:/ffmpeg/bin/ffmpeg.exe 从预览抽帧并目视检查。

| 图 | 请求时间 | 可见效果 |
| --- | ---: | --- |
| renders/task006-sub1.png | 0.9 秒 | 首句开头已累积至「一千多年前，」 |
| renders/task006-sub2.png | 2.9 秒 | 首句累积至「……蒙哥亲」，白字和黑描边清楚 |
| renders/task006-sub3.png | 4.7 秒 | 在原标点后开始第二行，上一行保留，字幕仍位于底部中央 |

抽帧中的累积字数与首句时间轴相符。字幕按音频起点和句长同步，每个字的时点为均分近似。

## CP2 · 15 秒成片与音画核验

CP1 d69e6dc 已推送。去掉预览时限，执行完整合成。

```powershell
python tools/compose.py --video renders/local/testclip-15s.mp4 --wav E:/aiWork/tts/test-output/line01.wav E:/aiWork/tts/test-output/line02.wav E:/aiWork/tts/test-output/line03.wav --text '一千多年前，钓鱼城下，蒙古大汗蒙哥亲自督战，他没想到，一座山城会成为他最后的战场。' '为什么砖头会突然变大？因为英国人开始按块收税了。' '这个机关只要有人踩上去，就会发出像夜莺一样的叫声。' --output renders/local/compose-test.mp4
```

本地成片为 E:/aiWork/火柴人视频制作/lowpoly-video-studio/renders/local/compose-test.mp4。ffprobe 解码确认 H.264 视频与 AAC 音频双流均为 15.000 秒，视频为 540×960、24 fps、360 帧，文件共 1,744,675 字节。git check-ignore 确认该文件在忽略范围内。

| 句子 | 起点 | 原始时长 | 逐字间隔 |
| --- | ---: | ---: | ---: |
| 第一句 | 0.000 秒 | 6.960 秒 | 0.193333 秒 |
| 第二句 | 7.210 秒 | 3.920 秒 | 0.178182 秒 |
| 第三句 | 11.380 秒 | 3.840 秒 | 0.166957 秒 |

第一、二句之后各有 0.250 秒静音。旁白连同停顿共 15.220 秒，尾部按画面时长截去 0.220 秒，无尾部补静音。第三句音频尾部随时间轴裁切，末字「声」及句号的字幕事件起点在约 15.053 秒，因此未进入画面。

将成片音轨和原 WAV 用 FFmpeg 解码为 8 kHz 单声道 PCM，各抽取句内 0.5–1.0 秒的音频窗进行波形相关校验。三句在上述起点的相关系数分别为 0.9986、0.9993、0.9992，±10 ms 搜索内的最佳偏移均为 0.000 ms。两个静音段各核验一个内部窗口，解码峰值均为 0。

| 图 | 请求时间 | 目视结果 |
| --- | ---: | --- |
| renders/task006-sub4.png | 6.500 秒 | 第一句后半，两行都在安全边距内 |
| renders/task006-sub5.png | 10.800 秒 | 第二句按原问号断行，第一行保留 |
| renders/task006-sub6.png | 14.875 秒 | 第三句按原逗号断行，白字黑描边在角色前仍清楚 |

结论：合成链可用，逐字累积效果清楚，句端与旁白时间轴匹配。均分字幕的字点在实际旁白停顿或语速变化处会提前或滞后，末句受固定片长裁切。本次 15 秒片 FFmpeg 编码 0.803 秒，脚本全程 1.115 秒。以同分辨率、同帧率和类似内容线性估算，60 秒片合成约 4.5 秒。
