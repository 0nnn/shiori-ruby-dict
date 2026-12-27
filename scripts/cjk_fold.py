"""Unambiguous 1:1 CJK Simplified/Traditional -> Japanese Shinjitai folding map.

Must stay bit-identical with `com.asahi.shiori.lyrics.ruby.CjkVariantFolder` in Shiori Android client.
Ambiguous 1-to-many Simplified characters (e.g. 发->発/髪, 叶->葉/叶, 后->後/后, 云->雲/云, 里->裏/里,
干->乾/幹, 面->面/麺, 台->台/臺, 钟->鐘/鍾) are intentionally excluded from single-char folding.
"""

from __future__ import annotations

# Clean 1:1 unambiguous mappings: each token is "<src><dst>" (strictly 2 chars, src != dst)
_RAW_PAIRS = (
    # Simplified Chinese -> Japanese Shinjitai
    "爱愛 恶悪 压圧 罢罷 摆擺 败敗 颁頒 办辦 帮幫 绑綁 报報 辈輩 贝貝 备備 笔筆 币幣 毕畢 闭閉 边辺 编編 变変 标標 别別 宾賓 滨浜 并並 补補 "
    "苍蒼 仓倉 层層 产産 长長 场場 厂廠 车車 彻徹 尘塵 衬襯 惩懲 迟遅 齿歯 冲沖 筹籌 处処 传伝 创創 词詞 聪聰 从従 错錯 "
    "达達 带帯 贷貸 单単 弹弾 档檔 导導 岛島 邓鄧 敌敵 递逓 电電 垫墊 淀澱 东東 冻凍 动動 栋棟 斗闘 读読 赌賭 锻鍛 队隊 对対 吨頓 顿頓 夺奪 "
    "鹅鵝 额額 儿児 尔爾 饵餌 "
    "罚罰 阀閥 烦煩 饭飯 范範 贩販 访訪 纺紡 飞飛 费費 纷紛 坟墳 奋奮 愤憤 丰豊 风風 疯瘋 锋鋒 凤鳳 肤膚 辐輻 抚撫 辅輔 复復 负負 妇婦 缚縛 "
    "该該 盖蓋 赶趕 刚鋼 钢鋼 纲綱 岗崗 阁閣 个個 给給 宫宮 贡貢 沟溝 钩鉤 购購 构構 顾顧 关関 观観 馆館 惯慣 贯貫 广広 归帰 龟亀 规規 轨軌 闺閨 贵貴 滚滾 过過 "
    "骇駭 汉漢 贺賀 黑黒 红紅 鸿鴻 壶壺 护護 华華 划劃 话話 怀懐 坏壊 欢歓 环環 还還 换換 唤喚 焕煥 辉輝 挥揮 毁毀 汇匯 绘絵 贿賄 货貨 获獲 祸禍 "
    "机機 击撃 积積 极極 辑輯 级級 几幾 挤擠 计計 记記 纪紀 际際 剂剤 继継 绩績 夹挟 假仮 价価 驾駕 坚堅 间間 监監 艰艱 检検 简簡 碱鹼 见見 剑剣 舰艦 渐漸 鉴鑑 键鍵 浆漿 讲講 奖奨 娇嬌 骄驕 胶膠 搅攪 缴繳 较較 阶階 节節 杰傑 洁潔 结結 仅僅 紧緊 谨謹 进進 经経 惊驚 鲸鯨 颈頸 净浄 竞競 镜鏡 纠糾 驹駒 举挙 剧劇 据拠 惧懼 卷巻 绢絹 决決 诀訣 绝絶 觉覚 军軍 骏駿 "
    "开開 凯凱 颗顆 壳殻 课課 恳懇 库庫 裤褲 夸誇 块塊 宽寛 矿鉱 况況 旷曠 亏虧 窥窺 馈饋 扩拡 阔闊 "
    "莱萊 赖賴 兰蘭 拦攔 栏欄 蓝藍 览覧 懒懶 烂爛 捞撈 劳労 涝澇 乐楽 泪涙 类類 离離 连連 怜憐 帘簾 莲蓮 联聯 脸臉 练練 炼錬 链鏈 粮糧 两両 谅諒 辆輛 辽遼 疗療 猎猟 邻隣 临臨 鳞鱗 凛凜 赁賃 灵霊 铃鈴 领領 岭嶺 刘劉 馏餾 龙竜 笼籠 聋聾 垄壟 拢攏 卢盧 芦蘆 颅顱 卤鹵 鲁魯 陆陸 录録 赂賂 驴驢 铝鋁 屡屢 缕縷 虑慮 绿緑 滤濾 孪孿 峦巒 挛攣 轮輪 伦倫 沦淪 论論 罗羅 萝蘿 逻邏 锣鑼 骡騾 络絡 "
    "妈媽 马馬 玛瑪 码碼 骂罵 吗嗎 买買 迈邁 卖売 脉脈 瞒瞞 满満 贸貿 门門 闷悶 们們 梦夢 谜謎 觅覓 绵綿 灭滅 鸣鳴 铭銘 谋謀 亩畝 "
    "纳納 难難 挠撓 恼惱 脑脳 闹鬧 拟擬 腻膩 酿醸 鸟鳥 宁寧 拧擰 纽紐 农農 浓濃 诺諾 "
    "殴毆 鸥鷗 呕嘔 "
    "盘盤 庞龐 抛拋 赔賠 喷噴 骗騙 飘飄 贫貧 频頻 评評 凭憑 泼撥 颇頗 扑撲 铺鋪 谱譜 "
    "栖棲 齐斉 脐臍 骑騎 岂豈 启啓 气気 弃棄 迁遷 牵牽 签簽 谦謙 铅鉛 钱銭 钳鉗 谴譴 枪槍 强強 墙牆 抢搶 乔喬 侨僑 桥橋 窍竅 钦欽 亲親 轻軽 倾傾 氢氫 庆慶 穷窮 琼瓊 驱駆 躯軀 趋趨 权権 劝勧 确確 鹊鵲 "
    "让譲 饶饒 扰擾 绕繞 热熱 认認 韧韌 荣栄 绒絨 软軟 锐鋭 润潤 "
    "萨薩 赛賽 伞傘 丧喪 扫掃 涩渋 杀殺 纱紗 筛篩 晒曬 删刪 闪閃 陕陝 伤傷 赏賞 烧焼 设設 摄撮 审審 婶嬸 肾腎 渗滲 胜勝 绳縄 圣聖 师師 诗詩 狮獅 时時 识識 实実 蚀蝕 驶駛 势勢 视視 试試 饰飾 释釈 适適 兽獣 书書 输輸 术術 树樹 竖竪 帅帥 谁誰 顺順 说説 硕碩 丝糸 饲飼 耸聳 怂慫 颂頌 讼訟 诵誦 苏蘇 肃粛 诉訴 虽雖 岁歳 碎砕 孙孫 损損 笋筍 缩縮 锁鎖 "
    "态態 贪貪 摊攤 滩灘 坛壇 谈談 叹嘆 汤湯 烫燙 讨討 腾騰 题題 屉屜 贴貼 铁鉄 厅庁 听聴 铜銅 统統 头頭 图図 涂塗 团団 颓頹 驼駝 椭楕 "
    "袜襪 顽頑 网網 为為 围囲 违違 维維 伟偉 伪偽 纬緯 卫衛 纹紋 闻聞 稳穏 问問 窝窩 蜗蝸 乌烏 呜嗚 无無 吴呉 务務 误誤 雾霧 "
    "锡錫 习習 袭襲 戏戯 细細 虾蝦 吓嚇 纤繊 鲜鮮 闲閑 贤賢 衔銜 显顕 险険 县県 现現 线線 宪憲 馅餡 羡羨 乡郷 详詳 响響 项項 销銷 晓暁 啸嘯 协協 胁脅 谐諧 携攜 泻瀉 谢謝 兴興 绣繍 锈銹 须須 许許 绪緒 续続 轩軒 悬懸 选選 癣癬 绚絢 勋勲 寻尋 询詢 训訓 讯訊 逊遜 "
    "鸦鴉 鸭鴨 哑唖 亚亜 烟煙 严厳 盐塩 颜顔 厌厭 艳艶 验験 焰焔 扬揚 阳陽 杨楊 养養 痒癢 样様 摇揺 谣謡 药薬 爷爺 业業 页頁 仪儀 遗遺 蚁蟻 义義 亿億 忆憶 艺芸 议議 异異 译訳 谊誼 阴陰 银銀 饮飲 隐隠 应応 婴嬰 鹰鷹 营営 蝇蠅 赢贏 拥擁 咏詠 涌湧 优優 忧憂 犹猶 邮郵 诱誘 鱼魚 娱娯 渔漁 屿嶼 语語 狱獄 预予 员員 园園 圆円 缘縁 远遠 愿願 约約 阅閲 跃躍 陨隕 运運 晕暈 韵韻 蕴蘊 "
    "杂雑 灾災 载載 攒攢 暂暫 赞賛 脏臓 凿鑿 枣棗 责責 择択 则則 泽沢 贼賊 赠贈 闸閘 诈詐 债債 斩斬 盏盞 崭嶄 战戦 栈桟 绽綻 张張 涨漲 帐帳 账帳 胀脹 赵趙 这這 侦偵 针針 诊診 镇鎮 阵陣 挣掙 睁睜 证証 郑鄭 织織 职職 执執 质質 终終 肿腫 种種 众衆 轴軸 皱皺 骤驟 诸諸 烛燭 铸鋳 驻駐 筑築 专専 砖磚 转転 赚賺 妆妝 庄荘 桩樁 锥錐 坠墜 缀綴 准準 浊濁 兹茲 资資 综綜 踪蹤 总総 纵縦 组組 诅詛 钻鑽 "
    # Kyujitai / Traditional Chinese -> Japanese Shinjitai
    "亞亜 惡悪 壓圧 圍囲 醫医 爲為 壹壱 榮栄 營営 衛衛 銳鋭 圓円 緣縁 艷艶 應応 歐欧 毆殴 穩穏 假仮 價価 畫画 會会 壞壊 懷懐 繪絵 擴拡 殼殻 覺覚 學学 嶽岳 樂楽 勸勧 卷巻 歡歓 罐缶 觀観 關関 陷陥 氣気 戲戯 僞偽 犧犠 舊旧 據拠 舉挙 峽峡 挾挟 狹狭 曉暁 區区 驅駆 徑径 溪渓 經経 繼継 莖茎 螢蛍 輕軽 鷄鶏 藝芸 擊撃 缺欠 儉倹 劍剣 圈圏 檢検 權権 獻献 縣県 險険 顯顕 驗験 嚴厳 廣広 恆恒 黃黄 鑛鉱 號号 國国 黑黒 穀谷 碎砕 濟済 齋斎 劑剤 櫻桜 冊册 殺殺 雜雑 參参 慘惨 棧桟 蠶蚕 贊賛 殘残 絲糸 齒歯 兒児 辭辞 濕湿 實実 寫写 釋釈 壽寿 收収 從従 澁渋 獸獣 縱縦 肅粛 處処 緒緒 敍叙 獎奨 將将 燒焼 稱称 證証 乘乗 剩剰 壤壌 釀醸 讓譲 條条 淨浄 疊畳 繩縄 觸触 囑嘱 眞真 寢寝 愼慎 盡尽 圖図 粹粋 醉酔 隨随 髓髄 數数 樞枢 瀨瀬 聲声 靜静 齊斉 攝摂 竊窃 專専 戰戦 淺浅 潛潜 纖繊 踐践 錢銭 禪禅 雙双 壯壮 搜捜 插挿 巢巣 爭争 瘦痩 總総 莊荘 裝装 騷騒 增増 憎憎 臟臓 藏蔵 贈贈 屬属 續続 墮堕 對対 體体 帶帯 滯滞 瀧滝 擇択 澤沢 單単 擔担 膽胆 團団 彈弾 斷断 癡痴 遲遅 晝昼 蟲虫 鑄鋳 廳庁 徵徴 聽聴 勅敕 鎭鎮 遞逓 鐵鉄 轉転 點点 傳伝 黨党 盜盗 燈灯 當当 鬪闘 德徳 獨独 讀読 屆届 貳弐 惱悩 腦脳 霸覇 廢廃 拜拝 賣売 麥麦 發発 拔抜 繁繁 晚晩 蠻蛮 祕秘 濱浜 拂払 佛仏 併併 並並 變変 邊辺 辨弁 瓣弁 辯弁 舖舗 步歩 穗穂 寶宝 褒褒 豐豊 沒没 飜翻 萬万 滿満 脈脈 默黙 餅餅 戾戻 彌弥 藥薬 譯訳 豫予 餘余 與与 譽誉 搖揺 樣様 謠謡 來来 賴頼 亂乱 覽覧 略略 龍竜 虜虜 兩両 獵猟 綠緑 淚涙 壘塁 類類 勵励 禮礼 隸隷 靈霊 齡齢 戀恋 爐炉 勞労 樓楼 錄録 灣湾 龜亀 遙遥"
)


def _build_map() -> dict[str, str]:
    table: dict[str, str] = {}
    for token in _RAW_PAIRS.split():
        assert len(token) == 2, f"Invalid pair token: {token!r}"
        src, dst = token[0], token[1]
        if src != dst and src not in table:
            table[src] = dst
    return table


UNAMBIGUOUS_MAP: dict[str, str] = _build_map()


def is_kana(ch: str) -> bool:
    code = ord(ch)
    return (0x3040 <= code <= 0x309F) or (0x30A0 <= code <= 0x30FF)


def is_cjk_ideograph(ch: str) -> bool:
    code = ord(ch)
    return (0x4E00 <= code <= 0x9FFF) or (0x3400 <= code <= 0x4DBF) or ch == "々"


def fold_char(ch: str) -> str:
    return UNAMBIGUOUS_MAP.get(ch, ch)


def fold_text(text: str) -> str:
    return "".join(UNAMBIGUOUS_MAP.get(ch, ch) for ch in text)


def fold_for_fingerprint(line: str) -> str:
    out: list[str] = []
    for ch in line:
        folded = UNAMBIGUOUS_MAP.get(ch, ch)
        if is_kana(folded) or is_cjk_ideograph(folded):
            out.append(folded)
    return "".join(out)


def fold_metadata_key(text: str) -> str:
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if 0xFF01 <= code <= 0xFF5E:
            ch = chr(code - 0xFEE0)
        ch = UNAMBIGUOUS_MAP.get(ch, ch).lower()
        if ch.isalnum() or is_kana(ch) or is_cjk_ideograph(ch):
            out.append(ch)
    return "".join(out)
