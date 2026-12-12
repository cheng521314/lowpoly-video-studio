# TASK-108 EP03《竹水管》全流程制作

先读 EDITING-STANDARD.md，全部按标准执行。成片无字幕版。

## 输入
assets/EP03_竹水管_28镜分镜图片/ 28张（Orion已验收：BOOM框文字正确、人物一致、一景多机位）。

## 1 生成28镜
本地H3纯视频无音轨，480x832 24fps约3秒/镜，renders/ep03/shots/shot-01..28.mp4。
运动提示词通用后缀：big exaggerated cartoon motion, fast lively movement, camera slowly pushes in, no speech, no subtitles, keep comic burst frame and its text stable and readable, characters keep same design
逐镜动作：1 water gushing from bamboo pipe, craftsman proud 2 neighbor carrying water buckets stops shocked 3 neighbor points and questions angrily 4 craftsman walks up stone path into bamboo forest 5 craftsman taps thick bamboo choosing 6 dragging cut bamboo downhill 7 chiseling bamboo joints 8 red-hot iron rod smoking through joint 9 lifting bamboo tube looking through it 10 connecting bamboo pipes on hillside 11 wrapping joint with rope and paste 12 camera pans along pipe down slope 13 cross-section water flowing downhill 14 spring water entering pipe mouth 15 crowd gathering at pipe outlet 16 water bursts out crowd cheering 17 neighbor catches water amazed 18 villagers washing clothes and vegetables 19 neighbor secretly connecting his own pipe 20 pipe going up over roof uneven 21 no water dripping neighbor shocked 22 craftsman points at high point of pipe 23 water flows again neighbor jumps happy 24 neighbor thumbs up convinced 25 sunset pipe through village camera pulls back 26 modern villagers using bamboo pipe 27 craftsman hugs bamboo pipe smiling 28 sunset wide shot village and pipe

## 2 旁白（Qwen3-TTS原音色，28段）
1 山顶的泉水，居然自己流进了他家！
2 邻居挑着水桶，看傻了。
3 没水泵，没电，这水凭什么往上走？
4 竹匠扛起柴刀，进了竹林。
5 专挑又粗又直的老竹子。
6 砍倒，拖下山。
7 最难的，是打通竹节。
8 铁钎烧红，一节一节捅过去。
9 竹节全通，就成了天然水管。
10 一根接一根，从山泉接到村里。
11 接头处，缠上麻绳，抹上桐油灰。
12 水管顺着山坡，一路往下走。
13 原来水往低处流，只要源头够高。
14 泉眼比村子高，水就自己压过来。
15 开闸那天，全村人都围了过来。
16 竹管一通，水哗哗喷出来！
17 邻居伸手接水，不敢相信。
18 从此洗衣做饭，再不用挑水。
19 可邻居不服，也接了一根。
20 他把管子接得忽高忽低。
21 结果水堵在半路，一滴不流。
22 竹匠摇头：管子必须一路往下，不能有高点。
23 改完坡度，水立刻通了。
24 邻居服气，竖起大拇指。
25 这套竹水管，古人用了两千年。
26 直到今天，有些山村还在用。
27 一根竹子，藏着连通器的智慧。
28 山上的水，至今还在自己流进他家。

## 3 剪辑（按EDITING-STANDARD）
旁白去空白、语速约300字/分（必要时atempo1.1-1.15）、段间空白≤0.25秒；每镜时长=旁白+0.25秒；1080x1920；无字幕无贴字（BOOM框已在画面里）；音效：水流、砍竹、喷水欢呼低音量不盖旁白。成片 renders/ep03/ep03-bamboo-final.mp4，目标65-75秒，完整解码检查，git add -f 成片push，STATUS记录时长。
