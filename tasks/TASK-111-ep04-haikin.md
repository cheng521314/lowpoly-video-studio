# TASK-111 EP04《明朝海禁》制作（新流程）

先读 EDITING-STANDARD.md。Orion已验收28张分镜（episodes/明朝海禁/分镜/），BOOM框文字正确。

## 流程（用户2026-12-12定）
不出旁白音频。成片=画面+场景音效+字幕文件；用户在视频编辑项目里按字幕生成旁白/封面/成品字幕。

## 1 生成28镜
本地H3纯视频无音轨，480x832 24fps约3秒/镜，episodes/明朝海禁/shots/shot-01..28.mp4。
通用后缀：big exaggerated cartoon motion, fast lively movement, camera slowly pushes in, no speech, no subtitles, keep comic burst frame and its text stable and readable, characters keep same design
逐镜：1 harbor full of foreign ships, hero confused 2 workers loading silk and porcelain 3 soldiers patrolling dock 4 hero carries crate to ship excited 5 soldier stops hero 6 soldier points at notice, crate dragged away 7 hero argues pointing at foreign ship 8 foreign ships sailing in and out 9 soldier waves and walks away 10 hero hiding behind crates watching 11 ship captain takes paper from robe 12 hero tails captain handing paper 13 two halves of document fit together close-up 14 soldier waves captain through 15 glowing document close-up 16 document unfolds red seal 17 foreign envoys carrying tribute into city 18 warehouse trading silk porcelain 19 balance scale silk vs silver 20 emperor on throne, merchant counting silver split screen 21 hero asking around, people shake heads 22 list of foreign envoys document 23 hero dejected 24 hero idea lightbulb 25 hero in foreign costume holding flag 26 small tribute box, mountain of rewards 27 harbor time passing ships unchanged 28 sunset harbor patrol writing record

## 2 剪辑+音效（无旁白）
每镜时长按字幕句长估算：语速300字/分，镜时长=句字数/5秒+0.25秒，下限1.8秒。1080x1920硬切，无烧录字幕。
音效轨：海浪码头环境底噪全程低音量；搬货、拦人喝止感（无语音）、纸张、银子碰撞、欢呼等动作音效逐镜贴，音量适中（用户后续混旁白，音效不要太满，峰值约-12dB）。
成片 episodes/明朝海禁/ep04-haikin-sfx.mp4，完整解码检查。

## 3 字幕文件
episodes/明朝海禁/ep04.srt，28条与镜时长严格对齐：
1 明朝明明禁止出海，港口却停满了外国船。
2 丝绸瓷器一箱箱往船上搬。
3 官兵就在码头巡逻，却没人被抓。
4 你也想跟着出海赚一笔。
5 刚把货搬上船，就被拦了下来。
6 官兵说，片板不得下海，货没收。
7 你不服，指着旁边的外国船。
8 人家天天进出，怎么没人管？
9 官兵只说了一句，他们不一样。
10 你躲在码头边，盯着那艘船。
11 船主下船，从怀里掏出一张纸。
12 你跟着他，看他把纸递给官兵。
13 官兵拿出另一半，一对，严丝合缝。
14 官兵立刻放行。
15 原来那不是普通的纸。
16 那是朝廷预先发的勘合。
17 外国船打着朝贡的名义来。
18 名义上是来进贡，实际上是来做生意。
19 一船丝绸换回一船白银。
20 朝廷要面子，商人要里子。
21 你想学，托人去办一张。
22 结果发现，勘合只发给外国使团。
23 本国商人，一张都拿不到。
24 于是有人动了歪脑筋。
25 编一个没人听过的国名，冒充使团来进贡。
26 贡品没多少，赏赐和生意一样不少。
27 海禁禁了一百多年。
28 纸面上，没人出海。

STATUS记录成片时长与路径。
