"""Collection-shell translations: (file, image name) -> (style, Japanese, English). No PS1 equivalent exists: all fresh."""
T={}
def add(style,f,rows):
    for n,j,e in rows:T[f,n]=(style,j,e)
L=[('TLMS0001','モードへ戻る','Mode Select'),('TLMS0002','前ページへ','Previous Page'),('TLMS0003','次ページへ','Next Page'),
('TLMS0004','ゲームプレイモード','Game Play Mode'),('TLMS0005','ギャラリーモード','Gallery Mode'),('TLMS0006','ガンバレット','Point Blank'),
('TLMS0007','ガンバァール','Point Blank 2'),('TLMS0008','ガンバリィーナ','Point Blank 3'),('TLMS0009','タイムクライシス','Time Crisis'),
('TLMS0010','オーバキューン','Oh! Bakyuuun'),('TLMS0011','タイムクライシス','Time Crisis'),('TLMS0012','プロジェクト','Project'),
('TLMS0013','タイタン','Titan'),('TLMS0014','レスキューショット','Rescue Shot'),('TLMS0015','ブービーぼー','Bubibo'),
('TLMS0016','エクストラ','Extra'),('TLMS0017','ステージ','Stage'),('TLMS0018','注意書き','Notice')]
add('label','TITLE1',L);add('label','TITLE9',L[1:3])
add('button','TITLE0',[('BACK','もどる','BACK'),('HAYI','はい','YES'),('IIE','いいえ','NO'),('YAMERU','やめる','QUIT')])
add('button','TITLE7',[('RESET','リセット','RESET')])
add('sign','TITLE9',[('TE3','もどる','BACK')])
# TITLE2 reuses names, so these are keyed by position in the container
add('bar','TITLE2',[((0,3,1,0),'オプション','OPTIONS'),((0,4,1,0),'もどる','BACK')])
add('level','TITLE2',[((0,5,1,0),'練習','TRAINING'),((0,5,1,1),'初級','BEGINNER'),((0,5,1,2),'上級','ADVANCED'),((0,5,1,3),'激ムズ','VERY HARD')])
add('pill','TITLE3',[('LOAD','ロード','LOAD'),('SAVE','セーブ','SAVE')])
add('frame','TITLE3',[('RED','ガンコン2調整','GUNCON 2'),('YELLOW','コントローラ','CONTROLLER'),('BLUE','サウンド','SOUND'),('GREEN','スクリーン','SCREEN')])
add('guncon','TITLE4',[('GUNCON2','の調整','SETUP')])
add('strip','TITLE4',[('NEW1P','１Ｐ側のガンコン２の照準を調整します','Player 1: GunCon 2 aim adjustment'),('NEW2P','２Ｐ側のガンコン２の照準を調整します','Player 2: GunCon 2 aim adjustment'),
('1PCONFIR','１Ｐ側のガンコン２の照準を確認してください','Player 1: please check your GunCon 2 aim'),('2PCONFIR','２Ｐ側のガンコン２の照準を確認してください','Player 2: please check your GunCon 2 aim'),
('AIM','照準が画面外です','Aim is off the screen'),((0,1,1,5),'Ａ・Ｂボタン：再調整','A or B button: readjust'),('TEN','十字マークの中心を狙って撃ってください','Aim at the center of the cross and shoot')])
C='memory card (PS2)';S='MEMORY CARD slot 1'
NOCARD=f'No {C}\nin {S}.';NOACC=f'Cannot access the\n{C}\nin {S}.';UNF=f'The {C}\nin {S}\nis not formatted.\nFormat it?'
def busy(w):return f'{w}...\nDo not remove the\n{C}\nor the controller.'
add('msg','TITLE8',[
('1_01','メモリーカード差込口１にメモリーカード（ＰＳ２）が挿入されていません。…このままゲームを開始しますか？',NOCARD+'\nAt least 180 KB of free\nspace is needed to save\nthis game\'s data.\nStart the game anyway?'),
('1_02','…アクセスできません。このままゲームを開始しますか？',NOACC+'\nStart the game anyway?'),
('1_03','…空き容量が不足しています。…最低180ＫＢ以上の空き容量が必要です。このままゲームを開始しますか？',f'Not enough free space on\nthe {C}\nin {S}.\nAt least 180 KB of free\nspace is needed to save\nthis game\'s data.\nStart the game anyway?'),
('1_04','ロード中です。…抜き差ししないで下さい。',busy('Loading')),
('1_05','オートロードに失敗しました。このままゲームを開始しますか？','Autoload failed.\nStart the game anyway?'),
('1_06','…挿入されていません。',NOCARD),('1_07','…アクセスできません。',NOACC),('1_08','…フォーマットされていません。フォーマットしますか？',UNF),
('1_09','…空き容量が足りません。新規作成には180ＫＢ以上の空き容量が必要です。',f'Not enough free space on\nthe {C}\nin {S}\nto save this game\'s data.\nAt least 180 KB of free\nspace is needed to create\na new file.'),
('1_10','…新しくデータをセーブします。よろしいですか？',f'Save new data to the\n{C}\nin {S}?'),
('1_11','…上書きセーブします。よろしいですか？',f'Overwrite the data on the\n{C}\nin {S}?'),
('1_12','セーブ中です。…抜き差ししないで下さい。',busy('Saving')),('1_13','セーブが完了しました。','Save completed.'),('1_14','セーブに失敗しました。','Save failed.'),
('1_15','セーブを中止しますか？','Cancel saving?'),('1_16','ロードを中止しますか？','Cancel loading?'),('1_17','…挿入されていません。',NOCARD),('1_18','…アクセスできません。',NOACC),
('1_19','このゲームのゲームデータがありません。','There is no data for\nthis game.'),('1_20','データをロードします。よろしいですか？','Load data?'),
('1_21','ロード中です。…抜き差ししないで下さい。',busy('Loading')),('1_22','ロードが完了しました。','Load completed.'),('1_23','ロードに失敗しました。','Load failed.'),('1_24','…フォーマットされていません。フォーマットしますか？',UNF),
('1_25','セーブを中止しますか？','Cancel saving?'),('1_26','フォーマット中です。…抜き差ししないで下さい。',busy('Formatting')),('1_27','フォーマットに失敗しました。','Format failed.'),
('1_28','フォーマットが完了しました。','Format completed.'),('1_29','セーブ中です。…抜き差ししないで下さい。',busy('Saving'))])

# Names the game joins from separate images: shift each word (texture pixels) so they read as one phrase
DX={'TLMS0011':66,'TLMS0012':-29,'TLMS0013':-99,'TLMS0014':52,'TLMS0015':-68,'TLMS0016':39,'TLMS0017':-57}
# found later: a corrupted-save message without a name, and the "no free space" notice with a button icon (@ marks its place)
add('msg','TITLE8',[((0,2,1,14),'このセーブデータは壊れています。"PlayStation 2"本体のブラウザ内で削除してください。','This save data is corrupted.\nPlease delete it in the\n"PlayStation 2" console\'s\nbrowser.')])
add('space','TITLE1',[('T230','メモリーカードに空き容量がありませんが、セーブせずにゲームを進めたい場合にはコントローラの○或いはガンコンのＢボタンを押してください。','There is not enough free space on the\nmemory card. To continue without\nsaving, press @ on the controller or\nthe B button on the GunCon.')])
