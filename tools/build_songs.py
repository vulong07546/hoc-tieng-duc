"""Tạo songs-data.js. Lời + giai điệu: dân ca / tác phẩm đã hết bản quyền.
Giai điệu viết kiểu LilyPond \\relative (tên nốt tiếng Đức: h = si, b = si giáng); ( ) = nhiều nốt cho một âm tiết.
Lời: '-' ngăn âm tiết, '~' = giữ âm tiết trước thêm một nốt, '+' = hai âm tiết chung một nốt.
Chạy: python tools/build_songs.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = {"c": 0, "d": 1, "e": 2, "f": 3, "g": 4, "a": 5, "h": 6}
SEMI = [0, 2, 4, 5, 7, 9, 11]
ALT = {"cis": ("c", 1), "dis": ("d", 1), "fis": ("f", 1), "gis": ("g", 1), "b": ("h", -1), "es": ("e", -1), "as": ("a", -1)}

def melody(start, lines):
    m = re.match(r"([a-h])('*)", start)
    prev = STEP[m[1]] + 7 * (3 + len(m[2]))      # c = C3
    dur, out = 1.0, []
    for ln in lines:
        groups, slur = [], False
        for tok in ln.replace("|", " ").split():
            m = re.fullmatch(r"([a-z]+)([',]*)(\d*)(\.?)([()]?)", tok)
            assert m, tok
            name, octv, d, dot, sl = m.groups()
            if d: dur = 4 / int(d) * (1.5 if dot else 1)
            if name == "r":
                groups[-1][-1][2] += dur; continue
            base, alt = ALT.get(name, (name, 0))
            st = STEP[base] + 7 * ((prev - STEP[base] + 3) // 7)
            st += 7 * (octv.count("'") - octv.count(","))
            prev = st
            note = [12 * (st // 7) + SEMI[st % 7] + alt + 12, dur, 0]   # midi, trường độ, nghỉ sau
            if slur: groups[-1].append(note)
            else: groups.append([note])
            if sl == "(": slur = True
            if sl == ")": slur = False
        assert not slur, ln
        out.append(groups)
    return out

def build_line(groups, text):
    """→ [[midi, số phách, nghỉ, chữ|None, hết từ?], ...]"""
    gs, res = [list(map(list, g)) for g in groups], []
    words = text.split(); k = 0
    for w in words:
        if w == "~":
            for n in gs[k]: res.append(n + [None, 0])
            k += 1; continue
        parts = w.split("-")
        # '+' nối hai từ vào một nốt
        for pi, p in enumerate(parts):
            last = pi == len(parts) - 1
            assert k < len(gs), ("thiếu nốt", text)
            g = gs[k]; k += 1
            sub = p.split("+")
            if len(sub) == 2:
                if len(g) == 1:
                    a = g[0]; g = [[a[0], a[1] / 2, 0], [a[0], a[1] / 2, a[2]]]
                res.append(g[0] + [sub[0], 1 if w in PLUS_WORDS else 0])
                res.append(g[1] + [sub[1], int(last)])
            else:
                res.append(g[0] + [p, int(last)])
                for n in g[1:]: res.append(n + [None, 0])
    assert k == len(gs), ("thừa nốt", text, k, len(gs))
    return res
PLUS_WORDS = {"in+der"}

def plain(text):
    return " ".join(w.replace("-", "").replace("+", " " if w in PLUS_WORDS else "") for w in text.split() if w != "~")

S = []
def song(id, title, vi, level, emoji, author, summary, bpm, start, mel, verses, glossary):
    M = melody(start, mel); vs = []
    for v in verses:
        rows = [r.strip() for r in v.strip().split("\n")]
        assert len(rows) == len(M), (id, len(rows), len(M))
        vs.append([])
        for r, g in zip(rows, M):
            de, tr = [x.strip() for x in r.split("=")]
            vs[-1].append({"de": plain(de), "vi": tr, "n": build_line(g, de)})
    S.append(dict(id=id, title=title, title_vi=vi, level=level, emoji=emoji, author=author, summary_vi=summary, bpm=bpm,
                  verses=vs, glossary=[dict(zip(("de", "vi"), [y.strip() for y in x.split("=")])) for x in glossary.split(";")]))

song("entchen", "Alle meine Entchen", "Đàn vịt con của tôi", "A1", "🦆", "Dân ca", "Bài hát thiếu nhi đầu tiên mà hầu như em bé Đức nào cũng thuộc.", 100, "c'",
 ["c8 d e f g4 g", "a8 a a a g2", "a8 a a a g2", "f8 f f f e4 e", "d8 d d d c2"],
 ["""Al-le mei-ne Ent-chen = Tất cả đàn vịt con của tôi
 schwim-men auf dem See, = bơi trên mặt hồ,
 schwim-men auf dem See, = bơi trên mặt hồ,
 Köpf-chen in das Was-ser, = đầu nhỏ chúi xuống nước,
 Schwänz-chen in die Höh. = đuôi nhỏ vểnh lên cao.""",
 """Al-le mei-ne Täub-chen = Tất cả đàn bồ câu của tôi
 gur-ren auf dem Dach, = gù trên mái nhà,
 gur-ren auf dem Dach, = gù trên mái nhà,
 fliegt eins in die Lüf-te, = một con bay lên trời,
 flie-gen al-le nach. = cả đàn bay theo.""",
 """Al-le mei-ne Hüh-ner = Tất cả đàn gà của tôi
 schar-ren in dem Stroh, = bới trong rơm,
 schar-ren in dem Stroh, = bới trong rơm,
 fin-den sie ein Körn-chen, = tìm được một hạt thóc,
 sind sie al-le froh. = là cả đàn vui mừng."""],
 "die Ente, -n = con vịt; der See, -n = cái hồ; der Kopf, Köpfe = cái đầu; der Schwanz, Schwänze = cái đuôi; das Huhn, Hühner = con gà; das Dach, Dächer = mái nhà; das Stroh = rơm; froh = vui")

song("bruder-jakob", "Bruder Jakob", "Anh Jakob (Kìa con bướm vàng)", "A1", "🔔", "Dân ca (gốc Pháp)", "Cùng giai điệu với “Kìa con bướm vàng”.", 104, "c'",
 ["d4 e fis d", "d e fis d", "fis g a2", "fis4 g a2", "a8. h16 a8 g fis4 d", "a'8. h16 a8 g fis4 d", "d a d2", "d4 a d2"],
 ["""Bru-der Ja-kob, = Anh Jakob ơi,
 Bru-der Ja-kob, = anh Jakob ơi,
 schläfst du noch? = anh còn ngủ à?
 Schläfst du noch? = Anh còn ngủ à?
 Hörst du nicht die Glo-cken? = Anh không nghe tiếng chuông sao?
 Hörst du nicht die Glo-cken? = Anh không nghe tiếng chuông sao?
 Ding dang dong, = Đinh đang đong,
 ding dang dong. = đinh đang đong."""],
 "der Bruder, Brüder = anh/em trai; schlafen = ngủ; noch = vẫn còn; hören = nghe; die Glocke, -n = cái chuông")

song("haenschen-klein", "Hänschen klein", "Bé Hans nhỏ", "A1", "🎒", "Dân ca / Franz Wiedemann", "Bé Hans một mình đi ra thế giới rộng lớn rồi quay về với mẹ.", 92, "c''",
 ["c8 a a4 | b8 g g4", "f8 g a b | c c c4", "c8 a a4 | b8 g g4", "f8 a c c | f,2", "g8 g g g | g a b4", "a8 a a a | a b c4", "c8 a a4 | b8 g g4", "f8 a c c | f,2"],
 ["""Häns-chen klein ging al-lein = Bé Hans nhỏ một mình đi
 in die wei-te Welt hi-nein. = ra thế giới rộng lớn.
 Stock und Hut steht ihm gut, = Gậy và mũ rất hợp với bé,
 ist gar wohl-ge-mut. = bé vui vẻ lắm.
 A-ber Mut-ter wei-net sehr, = Nhưng mẹ khóc nhiều,
 hat ja nun kein Häns-chen mehr. = vì giờ không còn bé Hans nữa.
 Da be-sinnt sich das Kind, = Thế là bé nghĩ lại,
 läuft nach Haus ge-schwind. = chạy thật nhanh về nhà."""],
 "allein = một mình; weit = rộng, xa; die Welt = thế giới; der Stock, Stöcke = cây gậy; der Hut, Hüte = cái mũ; weinen = khóc; sich besinnen = nghĩ lại; geschwind = nhanh")

song("summ", "Summ, summ, summ", "Vo ve, chú ong nhỏ", "A1", "🐝", "Hoffmann von Fallersleben", "Chú ong nhỏ bay vo ve đi tìm mật.", 92, "c''",
 ["d4 c | h2", "a8 h c a | g2", "h8 c d h | a h c a", "h8 c d h | a h c a", "d4 c | h2", "a8 h c a | g2"],
 ["""Summ, summ, summ! = Vo ve, vo ve!
 Bien-chen, summ her-um! = Ong nhỏ ơi, bay vo ve quanh đây!
 Ei, wir tun dir nichts zu-lei-de, = Chúng tớ không làm hại bạn đâu,
 flieg nun aus in Wald und Hei-de! = hãy bay ra rừng và đồng cỏ!
 Summ, summ, summ! = Vo ve, vo ve!
 Bien-chen, summ her-um! = Ong nhỏ ơi, bay vo ve quanh đây!""",
 """Summ, summ, summ! = Vo ve, vo ve!
 Bien-chen, summ her-um! = Ong nhỏ ơi, bay vo ve quanh đây!
 Such in Blu-men, such in Blüm-chen = Tìm trong hoa lớn, tìm trong hoa nhỏ
 dir ein Tröpf-chen, dir ein Krüm-chen! = một giọt mật, một mẩu phấn nhé!
 Summ, summ, summ! = Vo ve, vo ve!
 Bien-chen, summ her-um! = Ong nhỏ ơi, bay vo ve quanh đây!""",
 """Summ, summ, summ! = Vo ve, vo ve!
 Bien-chen, summ her-um! = Ong nhỏ ơi, bay vo ve quanh đây!
 Keh-re heim mit rei-cher Ha-be, = Hãy trở về với thật nhiều mật,
 bau uns man-che vol-le Wa-be! = xây cho chúng tớ những tổ đầy mật!
 Summ, summ, summ! = Vo ve, vo ve!
 Bien-chen, summ her-um! = Ong nhỏ ơi, bay vo ve quanh đây!"""],
 "die Biene, -n = con ong; summen = kêu vo ve; fliegen = bay; der Wald, Wälder = rừng; die Blume, -n = bông hoa; der Tropfen, - = giọt; heimkehren = trở về nhà; die Wabe, -n = tảng ong")

song("kuckuck", "Kuckuck, Kuckuck", "Chim cúc cu", "A1", "🐦", "Hoffmann von Fallersleben", "Tiếng chim cúc cu từ trong rừng báo mùa xuân sắp về.", 138, "c''",
 ["d4 h r | d h r | a g a | g2.", "a4 a h | c2 a4 | h h c | d2 h4", "d2 h4 | d2 h4 | c h a | g2."],
 ["""Kuck-uck, Kuck-uck, ruft’s aus dem Wald. = “Cúc cu, cúc cu”, tiếng gọi từ trong rừng.
 Las-set uns sin-gen, tan-zen und sprin-gen! = Chúng ta hãy hát, nhảy múa và tung tăng!
 Früh-ling, Früh-ling wird es nun bald. = Mùa xuân, mùa xuân sắp đến rồi.""",
 """Kuck-uck, Kuck-uck lässt nicht sein Schrein: = Cúc cu, cúc cu kêu mãi không thôi:
 Komm in die Fel-der, Wie-sen und Wäl-der! = Hãy ra cánh đồng, bãi cỏ và khu rừng!
 Früh-ling, Früh-ling, stel-le dich ein! = Mùa xuân, mùa xuân, hãy đến đi!""",
 """Kuck-uck, Kuck-uck, treff-li-cher Held! = Cúc cu, cúc cu, người hùng tuyệt vời!
 Was du ge-sun-gen, ist dir ge-lun-gen: = Điều bạn hát đã thành sự thật:
 Win-ter, Win-ter räu-met das Feld. = mùa đông, mùa đông đã rút lui."""],
 "rufen = gọi; singen = hát; tanzen = nhảy múa; springen = nhảy; der Frühling = mùa xuân; die Wiese, -n = bãi cỏ; der Held, -en = anh hùng; der Winter = mùa đông")

song("laterne", "Ich geh mit meiner Laterne", "Tôi đi cùng chiếc đèn lồng", "A1", "🏮", "Dân ca", "Trẻ em Đức hát khi rước đèn ngày Thánh Martin (11/11).", 92, "g'",
 ["d8 g4 g8 h g h d4. h4", "g8 a a a a h a g4. r4", "d8 g4 g8 h g h d4. h4", "g8 a4 a8 a h a g4. r4", "h8 d4 h8 g4", "h8 d4 h8 g4", "g8 a a a a h a g4. r4"],
 ["""Ich geh mit mei-ner La-ter-ne = Tôi đi cùng chiếc đèn lồng của tôi
 und mei-ne La-ter-ne mit mir. = và chiếc đèn lồng đi cùng tôi.
 Da o-ben leuch-ten die Ster-ne = Trên kia các vì sao tỏa sáng
 und un-ten, da leuch-ten wir. = và dưới này chúng tôi tỏa sáng.
 Mein Licht ist aus, = Đèn của tôi tắt rồi,
 ich geh nach Haus, = tôi đi về nhà,
 ra-bim-mel, ra-bam-mel, ra-bum. = ra-bim-mel, ra-bam-mel, ra-bum."""],
 "die Laterne, -n = đèn lồng; oben = ở trên; unten = ở dưới; leuchten = tỏa sáng; der Stern, -e = ngôi sao; das Licht, -er = ánh sáng, đèn; nach Hause gehen = đi về nhà")

song("fuchs", "Fuchs, du hast die Gans gestohlen", "Cáo ơi, mày trộm ngỗng", "A2", "🦊", "Ernst Anschütz", "Nhắc nhở chú cáo trả lại con ngỗng đã trộm.", 126, "c'",
 ["d4 e fis g | a a a a", "h g d' h | a2. r4", "h g d' h | a2. r4", "a g g g | g fis fis fis", "fis e fis e | d( fis a2)", "a4 g g g | g fis fis fis", "fis e fis e | d2. r4"],
 ["""Fuchs, du hast die Gans ge-stoh-len, = Cáo ơi, mày đã trộm con ngỗng,
 gib sie wie-der her, = trả nó lại đây,
 gib sie wie-der her! = trả nó lại đây!
 Sonst wird dich der Jä-ger ho-len = Nếu không bác thợ săn sẽ đến bắt mày
 mit dem Schieß-ge-wehr, = với khẩu súng săn,
 sonst wird dich der Jä-ger ho-len = nếu không bác thợ săn sẽ đến bắt mày
 mit dem Schieß-ge-wehr. = với khẩu súng săn.""",
 """Lie-bes Füchs-lein, lass dir ra-ten, = Cáo nhỏ thân mến, nghe lời khuyên nhé,
 sei doch nur kein Dieb, = đừng làm kẻ trộm,
 sei doch nur kein Dieb! = đừng làm kẻ trộm!
 Nimm, du brauchst nicht Gän-se-bra-ten, = Mày đâu cần thịt ngỗng quay,
 mit der Maus vor-lieb, = hãy vui lòng với con chuột,
 nimm, du brauchst nicht Gän-se-bra-ten, = mày đâu cần thịt ngỗng quay,
 mit der Maus vor-lieb. = hãy vui lòng với con chuột."""],
 "der Fuchs, Füchse = con cáo; die Gans, Gänse = con ngỗng; stehlen, gestohlen = trộm; sonst = nếu không thì; der Jäger, - = thợ săn; der Dieb, -e = kẻ trộm; vorliebnehmen mit = bằng lòng với; die Maus, Mäuse = con chuột")

song("alle-voegel", "Alle Vögel sind schon da", "Chim chóc đã về cả rồi", "A2", "🐤", "Hoffmann von Fallersleben", "Chim về ca hát chào mùa xuân.", 120, "g'",
 ["d4. fis8 a4 d | h d8( h) a2", "g4. a8 fis4 d | e2 d4 r", "a'4 a g g | fis a8( fis) e2", "a4 a g g | fis a8( fis) e2", "d4. fis8 a4 d | h d8( h) a2", "g4. a8 fis4 d | e2 d4 r"],
 ["""Al-le Vö-gel sind schon da, = Tất cả chim chóc đã về rồi,
 al-le Vö-gel, al-le! = tất cả, tất cả!
 Welch ein Sin-gen, Mu-si-ziern, = Nào là hát ca, nào là tấu nhạc,
 Pfei-fen, Zwit-schern, Ti-ri-liern! = huýt sáo, líu lo, ríu rít!
 Früh-ling will nun ein-mar-schiern, = Mùa xuân sắp tiến vào rồi,
 kommt mit Sang und Schal-le. = đến cùng tiếng hát rộn ràng.""",
 """Wie sie al-le lus-tig sind, = Chúng vui vẻ biết bao,
 flink und froh sich re-gen! = nhanh nhẹn và hớn hở!
 Am-sel, Dros-sel, Fink und Star = Chim hét, hoét, sẻ thông và sáo đá
 und die gan-ze Vo-gel-schar = cùng cả đàn chim
 wün-schen dir ein fro-hes Jahr, = chúc bạn một năm vui vẻ,
 lau-ter Heil und Se-gen. = toàn may mắn và phước lành."""],
 "der Vogel, Vögel = con chim; schon = đã, rồi; pfeifen = huýt sáo; zwitschern = hót líu lo; lustig = vui nhộn; flink = nhanh nhẹn; wünschen = chúc, mong; der Segen = phước lành")

song("schlaf-kindlein", "Schlaf, Kindlein, schlaf", "Ngủ đi, bé yêu", "A2", "🐑", "Dân ca", "Bài hát ru cổ rất quen thuộc.", 66, "c''",
 ["a4 g8 g | f4 r8", "f16( a) c8 c b b | a4 r8", "a8 b b g g | c c a", "a8 b b g g | c c a4", "b4 g8 g | f4 r"],
 ["""Schlaf, Kind-lein, schlaf! = Ngủ đi, bé yêu, ngủ đi!
 Der Va-ter hüt’t die Schaf, = Cha đang chăn cừu,
 die Mut-ter schüt-telt’s Bäu-me-lein, = mẹ rung cái cây nhỏ,
 da fällt her-ab ein Träu-me-lein. = một giấc mơ nhỏ rơi xuống.
 Schlaf, Kind-lein, schlaf! = Ngủ đi, bé yêu, ngủ đi!""",
 """Schlaf, Kind-lein, schlaf! = Ngủ đi, bé yêu, ngủ đi!
 Am Him-mel ziehn die Schaf, = Trên trời đàn cừu đang đi,
 die Stern-lein sind die Läm-mer-lein, = những ngôi sao nhỏ là cừu non,
 der Mond, der ist das Schä-fer-lein. = mặt trăng là chú bé chăn cừu.
 Schlaf, Kind-lein, schlaf! = Ngủ đi, bé yêu, ngủ đi!"""],
 "schlafen = ngủ; das Schaf, -e = con cừu; hüten = chăn, trông; schütteln = lắc, rung; herabfallen = rơi xuống; der Traum, Träume = giấc mơ; der Mond = mặt trăng; der Schäfer, - = người chăn cừu")

song("tannenbaum", "O Tannenbaum", "Ôi cây thông", "A2", "🎄", "Ernst Anschütz", "Bài hát Giáng sinh nổi tiếng về cây thông luôn xanh.", 92, "c'",
 ["d8 g8. g16 g4 a | h8. h16 h4.", "h8 a h c4 fis, | a g r8", "d'8 d h e4. d8 | d c c4.", "c8 c a d4. c8 | c h h4 r8", "d,8 g8. g16 g4 a | h8. h16 h4.", "h8 a h c4 fis, | a g r8"],
 ["""O Tan-nen-baum, o Tan-nen-baum, = Ôi cây thông, ôi cây thông,
 wie treu sind dei-ne Blät-ter! = lá của bạn bền bỉ biết bao!
 Du grünst nicht nur zur Som-mer-zeit, = Bạn không chỉ xanh vào mùa hè,
 nein, auch im Win-ter, wenn es schneit. = mà cả mùa đông khi tuyết rơi.
 O Tan-nen-baum, o Tan-nen-baum, = Ôi cây thông, ôi cây thông,
 wie treu sind dei-ne Blät-ter! = lá của bạn bền bỉ biết bao!""",
 """O Tan-nen-baum, o Tan-nen-baum, = Ôi cây thông, ôi cây thông,
 du kannst mir sehr ge-fal-len! = tôi thích bạn lắm!
 Wie oft hat nicht zur Weih-nachts-zeit = Biết bao lần vào dịp Giáng sinh
 ein Baum von dir mich hoch er-freut! = một cây như bạn làm tôi vui sướng!
 O Tan-nen-baum, o Tan-nen-baum, = Ôi cây thông, ôi cây thông,
 du kannst mir sehr ge-fal-len! = tôi thích bạn lắm!""",
 """O Tan-nen-baum, o Tan-nen-baum, = Ôi cây thông, ôi cây thông,
 dein Kleid will mich was leh-ren: = tấm áo của bạn muốn dạy tôi một điều:
 Die Hoff-nung und Be-stän-dig-keit = Hy vọng và sự bền lòng
 gibt Trost und Kraft zu je-der Zeit. = cho ta an ủi và sức mạnh mọi lúc.
 O Tan-nen-baum, o Tan-nen-baum, = Ôi cây thông, ôi cây thông,
 dein Kleid will mich was leh-ren. = tấm áo của bạn muốn dạy tôi một điều."""],
 "der Tannenbaum, -bäume = cây thông; treu = trung thành, bền bỉ; das Blatt, Blätter = chiếc lá; der Sommer = mùa hè; schneien = tuyết rơi; gefallen (+ Dativ) = làm ai thích; die Hoffnung = hy vọng; der Trost = sự an ủi; die Kraft, Kräfte = sức mạnh")

song("stille-nacht", "Stille Nacht", "Đêm thánh vô cùng", "A2", "🌟", "Joseph Mohr / Franz Xaver Gruber", "Bài hát Giáng sinh nổi tiếng nhất thế giới, ra đời ở Áo năm 1818.", 50, "c''",
 ["a8.( h16) a8 fis4. | a8. h16 a8 fis4.", "e'8.( dis16) e8 cis4. | d8.( cis16) d8 a4.", "h4 h8 d8.( cis16) h8 | a8. h16 a8 fis4.", "h4 h8 d8.( cis16) h8 | a8. h16 a8 fis4.", "e'4 e8 g8. e16 cis8 | d4.( fis4.)", "d8.( a16) fis8 a8. g16 e8 | d2."],
 ["""Stil-le Nacht, hei-li-ge Nacht! = Đêm yên lặng, đêm thánh!
 Al-les schläft, ein-sam wacht = Vạn vật ngủ say, chỉ còn thức
 nur das trau+te hoch-hei-li-ge Paar. = đôi vợ chồng thánh thiện thân thương.
 Hol-der Kna+be im lo-cki-gen Haar, = Hỡi bé trai dịu hiền tóc xoăn,
 schlaf in himm-li-scher Ruh, = hãy ngủ trong bình yên thiên đường,
 schlaf in himm-li-scher Ruh! = hãy ngủ trong bình yên thiên đường!""",
 """Stil-le Nacht, hei-li-ge Nacht! = Đêm yên lặng, đêm thánh!
 Hir-ten erst kund-ge-macht, = Các mục đồng được báo tin trước tiên,
 durch der En-gel Hal-le-lu-ja = qua lời Halleluja của các thiên thần
 tönt es laut von fern ~ und nah: = tin vang lên khắp xa gần:
 Christ, der Ret-ter, ist da, = Chúa Cứu Thế đã đến,
 Christ, der Ret-ter, ist da! = Chúa Cứu Thế đã đến!""",
 """Stil-le Nacht, hei-li-ge Nacht! = Đêm yên lặng, đêm thánh!
 Got-tes Sohn, o wie lacht = Con Thiên Chúa, ôi nụ cười
 Lieb aus dei-nem gött-li-chen Mund, = yêu thương nở trên môi Người,
 da uns schlägt die ret-ten-de Stund, = khi giờ cứu rỗi điểm cho chúng ta,
 Christ, in dei-ner Ge-burt, = hỡi Chúa, trong ngày Người ra đời,
 Christ, in dei-ner Ge-burt! = hỡi Chúa, trong ngày Người ra đời!"""],
 "still = yên lặng; heilig = thánh; wachen = thức; einsam = cô đơn; das Paar, -e = đôi, cặp; der Hirte, -n = người chăn cừu; der Engel, - = thiên thần; der Retter, - = người cứu; die Geburt, -en = sự ra đời")

song("nikolaus", "Lasst uns froh und munter sein", "Chúng ta hãy vui tươi", "A2", "🎅", "Dân ca", "Trẻ em hát vào đêm Thánh Nikolaus (5–6/12) và đặt đĩa chờ quà.", 126, "g'",
 ["g4 g g8( a) g( f) | e4 e e r", "f4 f f8( g) f( e) | d4 d d r", "c4 d e f | g8 a g a g4 r", "c4 g g8 a g( f) | e4 d g r", "c4 g g8 a g( f) | e4 d c r"],
 ["""Lasst uns froh und mun-ter sein = Chúng ta hãy vui tươi, hớn hở
 und uns recht von Her-zen freun! = và vui mừng từ tận đáy lòng!
 Lus-tig, lus-tig, tra-le-ra-le-ra! = Vui quá, vui quá, tra-la-la!
 Bald ist Ni-ko-laus-a-bend da, = Sắp đến đêm Nikolaus rồi,
 bald ist Ni-ko-laus-a-bend da! = sắp đến đêm Nikolaus rồi!""",
 """Dann stell ich den Tel-ler auf, = Rồi em đặt chiếc đĩa ra,
 Nik-laus legt ge-wiss was drauf. = chắc chắn ông Nikolaus sẽ để quà lên.
 Lus-tig, lus-tig, tra-le-ra-le-ra! = Vui quá, vui quá, tra-la-la!
 Bald ist Ni-ko-laus-a-bend da, = Sắp đến đêm Nikolaus rồi,
 bald ist Ni-ko-laus-a-bend da! = sắp đến đêm Nikolaus rồi!""",
 """Wenn ich schlaf, dann träu-me ich: = Khi em ngủ, em nằm mơ:
 Jetzt bringt Nik-laus was für mich. = bây giờ ông Nikolaus mang quà cho em.
 Lus-tig, lus-tig, tra-le-ra-le-ra! = Vui quá, vui quá, tra-la-la!
 Bald ist Ni-ko-laus-a-bend da, = Sắp đến đêm Nikolaus rồi,
 bald ist Ni-ko-laus-a-bend da! = sắp đến đêm Nikolaus rồi!""",
 """Wenn ich auf-ge-stan-den bin, = Khi em thức dậy,
 lauf ich schnell zum Tel-ler hin. = em chạy thật nhanh đến chiếc đĩa.
 Lus-tig, lus-tig, tra-le-ra-le-ra! = Vui quá, vui quá, tra-la-la!
 Bald ist Ni-ko-laus-a-bend da, = Sắp đến đêm Nikolaus rồi,
 bald ist Ni-ko-laus-a-bend da! = sắp đến đêm Nikolaus rồi!"""],
 "froh = vui; munter = hoạt bát, tươi tỉnh; sich freuen = vui mừng; das Herz, -en = trái tim; der Teller, - = cái đĩa; gewiss = chắc chắn; träumen = mơ; aufstehen = thức dậy")

song("alle-jahre", "Alle Jahre wieder", "Hằng năm lại đến", "A2", "🕯️", "Wilhelm Hey / Friedrich Silcher", "Bài hát Giáng sinh ngắn và dịu dàng.", 92, "a'",
 ["a4. h8 a4 g | fis2 e", "d4 e8( fis) g4 fis | e2. r4", "fis4 a h a | d2 cis4( h)", "a4 g8( fis) g4 a | fis2. r4"],
 ["""Al-le Jah-re wie-der = Hằng năm lại đến
 kommt das Chris-tus-kind = Chúa Hài Đồng giáng xuống
 auf die Er-de nie-der, = mặt đất này,
 wo wir Men-schen sind, = nơi con người chúng ta ở,""",
 """kehrt mit sei-nem Se-gen = mang phước lành của Người
 ein in je-des Haus, = vào từng ngôi nhà,
 geht auf al-len We-gen = trên mọi nẻo đường
 mit uns ein und aus, = cùng ta đi về,""",
 """ist auch mir zur Sei-te, = cũng ở bên cạnh tôi,
 still und un-er-kannt, = lặng lẽ, không ai hay,
 dass es treu mich lei-te = để tận tụy dẫn dắt tôi
 an der lie-ben Hand. = bằng bàn tay thương yêu."""],
 "das Jahr, -e = năm; wieder = lại; die Erde = trái đất; der Mensch, -en = con người; jeder = mỗi; der Weg, -e = con đường; die Seite, -n = bên, phía; leiten = dẫn dắt")

song("mond", "Der Mond ist aufgegangen", "Trăng đã lên rồi", "B1", "🌕", "Matthias Claudius / J. A. P. Schulz", "Bài hát buổi tối yên bình nhất của nước Đức.", 72, "c'",
 ["f4 g f b a | g2 f4", "a a a d c | b2 a4", "a a a b a | g2.", "f4 g f b a | g2 f4", "a a a d c | b2 a4", "a a a b a | g g f2"],
 ["""Der Mond ist auf-ge-gan-gen, = Trăng đã lên rồi,
 die gold-nen Stern-lein pran-gen = những ngôi sao vàng lấp lánh
 am Him-mel hell und klar; = trên bầu trời sáng trong;
 der Wald steht schwarz und schwei-get, = rừng đứng đen thẫm và lặng im,
 und aus den Wie-sen stei-get = và từ đồng cỏ dâng lên
 der wei-ße Ne-bel wun-der-bar. = làn sương trắng diệu kỳ.""",
 """Wie ist die Welt so stil-le = Thế gian sao mà yên ắng
 und in der Dämm-rung Hül-le = và trong màn hoàng hôn
 so trau-lich und so hold = thật ấm cúng và dịu dàng
 als ei-ne stil-le Kam-mer, = như một căn phòng yên tĩnh,
 wo ihr des Ta-ges Jam-mer = nơi mọi phiền muộn trong ngày
 ver-schla-fen und ver-ges-sen sollt. = hãy ngủ quên đi mất.""",
 """Seht ihr den Mond dort ste-hen? = Bạn có thấy mặt trăng kia không?
 Er ist nur halb zu se-hen = Ta chỉ thấy một nửa
 und ist doch rund und schön. = mà trăng vẫn tròn và đẹp.
 So sind wohl man-che Sa-chen, = Nhiều điều cũng như thế,
 die wir ge-trost be-la-chen, = ta vô tư cười nhạo,
 weil uns-re Au-gen sie nicht sehn. = vì mắt ta không nhìn thấy."""],
 "aufgehen = mọc lên; der Himmel = bầu trời; schweigen = im lặng; der Nebel, - = sương mù; wunderbar = tuyệt diệu; die Dämmerung = hoàng hôn; vergessen = quên; halb = một nửa; rund = tròn")

song("sternlein", "Weißt du, wie viel Sternlein stehen?", "Con có biết bao nhiêu vì sao?", "B1", "✨", "Wilhelm Hey", "Bài hát ru đếm sao, muỗi và cá.", 80, "f'",
 ["f8 g a4 a b8 g | d'8( c) c4", "a8 c c( b) b4 c8 b | a2", "f8 g a4 a b8 g | d'8( c) c4", "a8 c c( b) b4 c8 b | a2", "c8 a a( g) g4 d'8 b | b( a) a4", "c8 a a( g) g4 d'8 b | b( a) a4", "f8 g a4 a b8 g | d'4( c)", "a8 c c( b) b4 c8 b | a2"],
 ["""Weißt du, wie viel Stern-lein ste-hen = Con có biết bao nhiêu vì sao
 an dem blau-en Him-mels-zelt? = trên vòm trời xanh?
 Weißt du, wie viel Wol-ken ge-hen = Con có biết bao nhiêu đám mây
 weit-hin ü-ber al-le Welt? = trôi khắp thế gian?
 Gott der Herr hat sie ge-zäh-let, = Chúa đã đếm hết chúng,
 dass ihm auch nicht ei-nes feh-let = để không thiếu một cái nào
 an der gan-zen gro-ßen Zahl, = trong con số thật lớn ấy,
 an der gan-zen gro-ßen Zahl. = trong con số thật lớn ấy.""",
 """Weißt du, wie viel Mück-lein spie-len = Con có biết bao nhiêu chú muỗi nhỏ
 in der hei-ßen Son-nen-glut, = chơi đùa trong nắng nóng,
 wie viel Fisch-lein auch sich küh-len = bao nhiêu chú cá nhỏ tắm mát
 in der hel-len Was-ser-flut? = trong làn nước trong?
 Gott der Herr rief sie mit Na-men, = Chúa đã gọi tên từng con,
 dass sie all ins Le-ben ka-men, = để tất cả được ra đời,
 dass sie nun so fröh-lich sind, = để giờ đây chúng vui vẻ thế,
 dass sie nun so fröh-lich sind. = để giờ đây chúng vui vẻ thế."""],
 "wissen = biết; wie viel = bao nhiêu; die Wolke, -n = đám mây; zählen = đếm; fehlen = thiếu; die Zahl, -en = con số; die Mücke, -n = con muỗi; der Fisch, -e = con cá; fröhlich = vui vẻ")

song("wiegenlied", "Guten Abend, gut’ Nacht", "Bài hát ru của Brahms", "B1", "🌹", "Johannes Brahms", "Bài hát ru nổi tiếng khắp thế giới của Brahms.", 72, "g'",
 ["g8 g b4. g8 g4 | b4 r", "g8( b) es4 d4. c8 | c4( b)", "f8( g) as4 f f8( g) | as4 r", "f8( as) d8( c) b4 d | es4 r", "es,8 es es'2 c8 as | b2", "g8 es as4 b c | b2", "es,8 es es'2 c8 as | b2", "g8 es as4 g f | es2"],
 ["""Gu-ten A-bend, gut’ Nacht, = Chào buổi tối, chúc ngủ ngon,
 mit Ro-sen be-dacht, = được hoa hồng che phủ,
 mit Näg-lein be-steckt, = được hoa cẩm chướng điểm trang,
 schlupf un-ter die Deck! = hãy chui vào chăn!
 Mor-gen früh, wenn Gott will, = Sáng mai, nếu Chúa muốn,
 wirst du wie-der ge-weckt, = con sẽ lại được đánh thức,
 mor-gen früh, wenn Gott will, = sáng mai, nếu Chúa muốn,
 wirst du wie-der ge-weckt. = con sẽ lại được đánh thức.""",
 """Gu-ten A-bend, gut’ Nacht, = Chào buổi tối, chúc ngủ ngon,
 von Eng-lein be-wacht, = được các thiên thần canh giữ,
 die zei-gen im Traum = trong mơ họ chỉ cho con
 dir Christ-kind-leins Baum. = cây Giáng sinh của Chúa Hài Đồng.
 Schlaf nun se-lig und süß, = Giờ hãy ngủ thật êm và ngọt ngào,
 schau im Traum’s Pa-ra-dies, = ngắm thiên đường trong mơ,
 schlaf nun se-lig und süß, = giờ hãy ngủ thật êm và ngọt ngào,
 schau im Traum’s Pa-ra-dies. = ngắm thiên đường trong mơ."""],
 "der Abend, -e = buổi tối; die Nacht, Nächte = đêm; die Rose, -n = hoa hồng; die Decke, -n = cái chăn; wecken = đánh thức; bewachen = canh giữ; zeigen = chỉ, cho xem; süß = ngọt ngào; das Paradies = thiên đường")

song("heidenroeslein", "Heidenröslein", "Bông hồng trên đồng hoang", "B1", "🌷", "J. W. von Goethe / Heinrich Werner", "Thơ của Goethe: chàng trai và bông hồng nhỏ.", 76, "c'",
 ["fis4 fis8 a8.( g16) fis8 | e4 e8 e4.", "fis4 fis8 g( a) h | h4. a4 r8", "a4 g8 fis4 fis8 | fis4 e8 d4.", "d4 d8 d( e) fis | g4 fis8 e4 r8", "fis4 fis8 a8.( g16) fis8 | fis4. e4 r8", "fis4 a8 h4 h8 | a( h) cis d4.", "d4 h8 a4 fis8 | e8.( fis16 e8) d4 r8"],
 ["""Sah ein Knab ein Rös-lein stehn, = Một chàng trai thấy một bông hồng nhỏ,
 Rös-lein auf der Hei-den, = bông hồng nhỏ trên đồng hoang,
 war so jung und mor-gen-schön, = trẻ trung và đẹp như ban mai,
 lief er schnell, es nah zu sehn, = chàng chạy nhanh đến ngắm thật gần,
 sah’s mit vie-len Freu-den. = ngắm nhìn lòng đầy vui sướng.
 Rös-lein, Rös-lein, Rös-lein rot, = Hồng nhỏ, hồng nhỏ, hồng nhỏ đỏ thắm,
 Rös-lein auf der Hei-den. = bông hồng nhỏ trên đồng hoang.""",
 """Kna-be sprach: Ich bre-che dich, = Chàng nói: Ta sẽ hái em,
 Rös-lein auf der Hei-den! = bông hồng nhỏ trên đồng hoang!
 Rös-lein sprach: Ich ste-che dich, = Hồng đáp: Em sẽ đâm chàng,
 dass du e-wig denkst an mich, = để chàng mãi mãi nhớ đến em,
 und ich will’s nicht lei-den. = và em không chịu đâu.
 Rös-lein, Rös-lein, Rös-lein rot, = Hồng nhỏ, hồng nhỏ, hồng nhỏ đỏ thắm,
 Rös-lein auf der Hei-den. = bông hồng nhỏ trên đồng hoang."""],
 "der Knabe, -n = cậu bé, chàng trai; die Heide, -n = đồng hoang; jung = trẻ; nah = gần; die Freude, -n = niềm vui; brechen = bẻ, hái; stechen = đâm, chích; ewig = mãi mãi; denken an (+ Akk.) = nghĩ đến")

song("gedanken", "Die Gedanken sind frei", "Ý nghĩ là tự do", "B1", "🕊️", "Dân ca", "Bài ca về tự do tư tưởng, rất nổi tiếng ở Đức.", 126, "c''",
 ["g8 g c4 c e8( c) | g2", "g4 f d g | e c", "g' c c e8( c) | g2", "g4 f d g | e c", "c' h d d | c e", "e h d d | c e", "c a a c8( a) | g2", "g8 e' e( d) c4 h | c2."],
 ["""Die Ge-dan-ken sind frei, = Ý nghĩ là tự do,
 wer kann sie er-ra-ten? = ai đoán được chúng?
 Sie flie-gen vor-bei = Chúng bay vụt qua
 wie nächt-li-che Schat-ten. = như những chiếc bóng trong đêm.
 Kein Mensch kann sie wis-sen, = Không ai có thể biết chúng,
 kein Jä-ger er-schie-ßen, = không thợ săn nào bắn được,
 es blei-bet da-bei: = điều này mãi vẫn đúng:
 Die Ge-dan-ken sind frei! = Ý nghĩ là tự do!""",
 """Ich den-ke, was ich will = Tôi nghĩ điều tôi muốn
 und was mich be-glü-cket, = và điều làm tôi hạnh phúc,
 doch al-les in+der Still = nhưng tất cả trong thầm lặng
 und wie es sich schi-cket. = và đúng phép tắc.
 Mein Wunsch und Be-geh-ren = Ước muốn và khát khao của tôi
 kann nie-mand ver-weh-ren, = không ai ngăn cấm được,
 es blei-bet da-bei: = điều này mãi vẫn đúng:
 Die Ge-dan-ken sind frei! = Ý nghĩ là tự do!""",
 """Und ~ sperrt man mich ein = Và dù người ta giam tôi
 im fins-te-ren Ker-ker, = trong ngục tối,
 das al-les sind rein = tất cả những việc đó
 ver-geb-li-che Wer-ke; = đều hoàn toàn vô ích;
 denn mei-ne Ge-dan-ken = vì ý nghĩ của tôi
 zer-rei-ßen die Schran-ken = phá tan mọi rào cản
 und Mau-ern ent-zwei: = và những bức tường:
 Die Ge-dan-ken sind frei! = Ý nghĩ là tự do!"""],
 "der Gedanke, -n = ý nghĩ; frei = tự do; erraten = đoán ra; der Schatten, - = cái bóng; dabei bleiben = vẫn như vậy; der Wunsch, Wünsche = ước muốn; einsperren = giam; vergeblich = vô ích; die Mauer, -n = bức tường")

song("freude", "Freude, schöner Götterfunken", "Khúc ca niềm vui (Ode an die Freude)", "B1", "🎼", "Friedrich Schiller / Ludwig van Beethoven", "Giao hưởng số 9 của Beethoven; giai điệu là bài ca của Liên minh châu Âu.", 112, "c'",
 ["fis4 fis g a | a g fis e", "d d e fis | fis4. e8 e2", "fis4 fis g a | a g fis e", "d d e fis | e4. d8 d2", "e4 e fis d | e fis8( g) fis4 d", "e fis8( g) fis4 e | d e a,2", "fis'4 fis g a | a g fis e", "d d e fis | e4. d8 d2"],
 ["""Freu-de, schö-ner Göt-ter-fun-ken, = Niềm vui, tia lửa đẹp của thần linh,
 Toch-ter aus E-ly-si-um, = người con gái từ thiên đường Elysium,
 wir be-tre-ten feu-er-trun-ken, = chúng con bước vào, say ngọn lửa,
 Himm-li-sche, dein Hei-lig-tum! = hỡi đấng trên trời, đền thánh của Người!
 Dei-ne Zau-ber bin-den wie-der, = Phép màu của Người gắn kết lại
 was die Mo-de streng ge-teilt; = điều thói đời đã chia cắt;
 al-le Men-schen wer-den Brü-der, = mọi người trở thành anh em
 wo dein sanf-ter Flü-gel weilt. = nơi đôi cánh dịu êm của Người dừng lại."""],
 "die Freude, -n = niềm vui; der Funke, -n = tia lửa; die Tochter, Töchter = con gái; betreten = bước vào; der Zauber, - = phép màu; binden = gắn, buộc; streng = nghiêm khắc; teilen = chia; sanft = dịu dàng; der Flügel, - = cánh")

# Bài hiện đại còn bản quyền: chỉ giới thiệu + liên kết, không chép lời
MODERN = [
 ("99 Luftballons", "Nena", "A2", "🎈", "99 quả bóng bay gây ra cuộc chiến; bài hát tiếng Đức nổi tiếng nhất thế giới (1983)."),
 ("Major Tom (Völlig losgelöst)", "Peter Schilling", "B1", "🚀", "Phi hành gia trôi lơ lửng ngoài không gian; rất hay hát ở sân bóng."),
 ("Haus am See", "Peter Fox", "B1", "🏡", "Mơ về ngôi nhà bên hồ với con cháu."),
 ("Tage wie diese", "Die Toten Hosen", "A2", "🎉", "Những ngày ước gì không bao giờ kết thúc."),
 ("Auf uns", "Andreas Bourani", "B1", "🏆", "Bài hát gắn với World Cup 2014."),
 ("Das Beste", "Silbermond", "A2", "❤️", "Bài tình ca chậm, phát âm rõ, dễ nghe."),
 ("80 Millionen", "Max Giesinger", "A2", "👫", "Tìm được nhau giữa 80 triệu người."),
 ("Lieblingsmensch", "Namika", "A2", "😊", "Về người bạn mình quý nhất."),
 ("Atemlos durch die Nacht", "Helene Fischer", "A2", "🌃", "Bài Schlager ai ở Đức cũng biết."),
 ("Über sieben Brücken musst du gehn", "Karat", "B1", "🌉", "Bài ballad kinh điển của Đông Đức."),
]
# Video có người hát thật (nhúng từ YouTube, không tải về)
VIDEO = {"entchen": "VKH3TKLGw1s", "bruder-jakob": "Frb-w7qyb88", "haenschen-klein": "FuBEvX5yWPA", "summ": "PPhdEULxWnk",
 "kuckuck": "LhY8fkLGGIg", "laterne": "oixRjkUsV1g", "fuchs": "FbtqrXwjD3w", "alle-voegel": "tbQRhjVWsjU",
 "schlaf-kindlein": "JFHDfaSben8", "tannenbaum": "kjqtzRh_YU0", "stille-nacht": "DKz1eOyIfz8", "nikolaus": "pBIMFZ-q7mg",
 "alle-jahre": "ZFOHDQJ7x6k", "mond": "Lg3Qsf8W0mU", "sternlein": "30Ylp3tsp1E", "wiegenlied": "PrwrXPEe9YA",
 "heidenroeslein": "LwdbowK6VXs", "gedanken": "Zb-ABkcpLR4", "freude": "udOvf8LqLYg"}
# Video chính thức của bài hiện đại, cùng thứ tự với MODERN (chỉ nhúng, không tải về vì còn bản quyền)
MODERN_VIDEO = ["Fpu5a0Bl8eY", "KQRaj1vcnrs", "Vgwkxa-uGcE", "j09hpp3AxIE", "k9EYjn5f_nE",
 "LyYAQHDMqfA", "uC08L4xxjNM", "3ryohiCVq3M", "haECT-SerHk", "28MMYPoG8ag"]
assert len(MODERN_VIDEO) == len(MODERN)
# Tình ca nhẹ nhàng (còn bản quyền: chỉ nhúng video chính thức)
LOVE = [
 ("Ich lass für dich das Licht an", "Revolverheld", "A2", "💡", "Yêu là chịu làm những điều nho nhỏ vì người kia.", "9B9FhtsYQA8"),
 ("Halt dich an mir fest", "Revolverheld & Marta Jandová", "A2", "🤝", "Song ca nam nữ: hãy bám lấy anh khi em chới với.", "wCcJuN47UcY"),
 ("Du bist das Licht", "Gregor Meyle", "A2", "🕯️", "Em là ánh sáng của đời anh; mộc mạc, rất êm.", "VO9j9QXJx6E"),
 ("Weil ich dich liebe", "Marius Müller-Westernhagen", "A2", "🎸", "Vì anh yêu em; bản mộc, không dùng nhạc cụ điện.", "k1dKwqFwE-4"),
 ("Liebe ist", "Nena", "A2", "🌹", "Tình yêu là gì? Bản hát trực tiếp.", "BIJtWtjFdm8"),
 ("Wenn Worte meine Sprache wären", "Tim Bendzko", "B1", "💌", "Muốn tỏ tình mà không biết nói sao; hay để học Konjunktiv II.", "RsZvjqG2lec"),
 ("Und wenn ein Lied", "Söhne Mannheims", "B1", "🎶", "Một bài hát gửi đến người mình yêu.", "RtuW08ZIgvg"),
 ("Symphonie", "Silbermond", "B1", "🎻", "Bản ballad buồn về một cuộc tình đã tàn.", "deDquONycuA"),
 ("Bilder von dir", "Laith Al-Deen", "B1", "🖼️", "Những hình ảnh về em còn mãi trong anh.", "qyo_1QiYbJQ"),
 ("Weinst du", "Echt", "A2", "💧", "Em đang khóc à? Câu ngắn, từ dễ.", "yNzyktrWSWM"),
]
KIDS = {"entchen", "bruder-jakob", "haenschen-klein", "summ", "kuckuck", "laterne", "fuchs", "alle-voegel", "schlaf-kindlein", "nikolaus"}
for s in S:
    s["video"] = VIDEO[s["id"]]; s["kids"] = s["id"] in KIDS
order = {"A1": 0, "A2": 1, "B1": 2}
S.sort(key=lambda s: order[s["level"]])
assert len({s["id"] for s in S}) == len(S)
for s in S:
    ns = [n[0] for v in s["verses"] for l in v for n in l["n"]]
    print(f'{s["level"]} {s["title"]:38} {len(s["verses"])} lời  nốt {min(ns)}–{max(ns)}  phách/câu',
          [round(sum(n[1] + n[2] for n in l["n"]), 2) for l in s["verses"][0]])
with open(os.path.join(ROOT, "songs-data.js"), "w", encoding="utf-8", newline="\n") as f:
    f.write("// Tạo tự động bởi tools/build_songs.py – không sửa tay\nconst SONGS = " + json.dumps(S, ensure_ascii=False, separators=(",", ":")) + ";\n")
    f.write("const SONGS_MODERN = " + json.dumps([dict(zip(("title", "artist", "level", "emoji", "vi", "video"), (*m, v))) for m, v in zip(MODERN, MODERN_VIDEO)], ensure_ascii=False) + ";\n")
    f.write("const SONGS_LOVE = " + json.dumps([dict(zip(("title", "artist", "level", "emoji", "vi", "video"), m)) for m in LOVE], ensure_ascii=False) + ";\n")
print(len(S), "bài")
