"""GunBullet Quest wording that does not come straight from a table on the US disc. '|' = new line."""
# Japanese string offset in GAME01 -> our text. The US disc left these unused test lines in Japanese.
OWN={0x83cb58:"Apple - Ignore failed.<key>",0x83cbc0:"Dragon - Ignore failed.<key>",0x83d080:"Apple loses.<key>",0x83d0f8:"Dragon loses.<key>"}
for i,(a,b) in enumerate(((0x83d568,0x83d5c8),(0x83dae0,0x83db50),(0x83e0f8,0x83e190),(0x83e850,0x83e900)),1):OWN[a]=f"Apple wins. {i}<key>";OWN[b]=f"Dragon wins. {i}<key>"
SHORT={'Fresh Breath Prince':'F.B. Prince'}                         # 16 letters at most
ITEMS={19:'POWER MACHINEGUN'}
MONSTERS={'Spining Target':'Spinning Target'}
PLACES=["Forest Village","Beach Village","Old Man's Woods","Stone Circle","Rare's Woods","Volcanic Valley","Shrine","McDo Village","DunDo Village","Castle B2F","Castle B1F",
 "F.B. Village","Ruined Village","Army Camp","Desert Village","Prison Camp","The Elder's Village","Weird Woods","Mystic Village","Frontier Town","Tiny Town"]
WEIGHT=["Tiny","Thin","Normal","Fat","Very fat","Gigantic"]
STATUS=["Normal","Muddy","Dizzy","Poisoned"]
FORTUNE=["Very good","Good","Normal","Bad","Very bad"]
LABELS=[(72,"Durability"),(88,"Dexterity"),(104,"Agility"),(120,"Luck"),(136,"Weight"),(152,"Status"),(168,"Fortune")]
