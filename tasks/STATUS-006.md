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
