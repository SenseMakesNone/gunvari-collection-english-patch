"""Time Crisis: text for pictures that have no usable US version. Time Crisis story lines are fresh translations of the
Japanese subtitles (the US disc had voices only); names keep Namco's spelling."""
C='memory card (PS2)';S='MEMORY CARD slot 1'
_no=[f'No {C}',f'in {S}.','']
_acc=['Cannot access the',f'{C}',f'in {S}.']
_rem=[f'Do not remove the',f'{C}','or the controller.']
_need=["To save this game's data,",'at least 180 KB of free','space is needed.']
START='Start the game anyway?'
# sheets 0-4 are one run of 16-pixel lines, sheet 5 (red) stands alone
CARD=(_no+["To save this game's data,",'at least 180 KB','of free space','is needed.',START]+_acc+[START]
 +[f'The {C}',f'in {S} does','not have enough free space.',_need[0]]
 +['at least 180 KB of','free space is needed.','',START,'Loading.']+_rem+['Auto load failed.',START]+_no+_acc
 +[f'The {C}',f'in {S}','is not formatted.','Format it?',f'The {C}',f'in {S} does','not have enough free space','to save this game.','A new save needs','at least 180 KB','of free space.','New data will be saved to the',f'{C}',f'in {S}.','Is that OK?','Data on the memory card']
 +[f'(PS2) in {S}','will be overwritten.','Is that OK?','Saving.']+_rem+['Save completed.','Save failed.','Cancel saving?','Cancel loading?']+_no+['Cannot access the',f'{C}']
 +[f'in {S}.','There is no data','for this game.','Data will be loaded.','Is that OK?','Loading.']+_rem+['Load completed.','Load failed.',f'The {C}',f'in {S}','is not formatted.','Format it?','Cancel saving?'])
assert len(CARD)==80,len(CARD)
CARD5=['Formatting.']+_rem+['Format failed.','Format completed.','Saving.']+_rem+['This save data is corrupted.','Please delete it','in the "PlayStation 2"','console\'s Browser.','']
assert len(CARD5)==15
_father='Your father ended our royal line!'
# file: (picture, [(y, x0, x1, text)]); '' only clears
SUBS={
'D3/DEMO0_0.FHT':(16,[(0,0,184,"Our president's daughter Rachel"),(16,0,144,'has been kidnapped!'),(32,0,144,'This is my revenge!'),(48,0,160,'and rescue Rachel!'),(64,0,168,'A royal heir hungry for power,'),(80,0,168,'and a vast crime syndicate.'),(96,0,192,'One man stood against them.'),(112,0,112,''),(128,0,168,"The girl's dead by now!"),(144,0,72,"Don't come!"),(144,80,256,''),(160,0,160,'You came all this way,'),(176,0,120,'so let me entertain you.'),(176,128,256,''),(192,0,64,'With this!'),(192,64,168,''),(208,128,232,'Enter his castle'),(224,0,176,_father)]),
'D3/DEMO1_0.FHT':(11,[(0,0,None,'Soon this country'),(16,0,None,'will be mine.'),(32,0,None,'This is my revenge!'),(48,0,None,'How I have dreamed'),(64,0,None,'of this day!'),(80,0,72,'Wh-what?!'),(80,80,152,'An intruder!'),(96,0,40,'What?!'),(96,48,128,"Don't worry."),(112,0,None,'My men will finish him'),(128,0,None,'off right away.'),(144,0,None,'There he is! Fire!'),(160,0,None,_father)]),
'D3/DEMO2_0.FHT':(15,[(0,0,120,"Stay back! It's a trap!"),(0,128,192,'Give it up.'),(16,0,112,"She's up in that tower."),(16,113,256,"She'll be dead by now!")]),
'D3/DEMO2_3.FHT':(7,[(0,0,None,'Look out!'),(16,0,96,'I am Sherudo,'),(16,97,256,'the man who will rule this land.'),(32,0,None,"So you're the fool who"),(48,0,None,'came to rescue Rachel?'),(64,0,None,'You came all this way,'),(80,0,120,'so let me entertain you.'),(80,128,256,'You killed my employer...'),(96,0,None,'There goes this job.'),(112,0,None,"But I can't let it end like this."),(128,0,None,"I'll use the girl"),(144,0,None,'for one more job.'),(160,0,None,'You get to stay behind here.')]),
'D3/DEMO3_3.FHT':(17,[(160,0,120,'So you made it here.'),(160,128,168,'So long!'),(176,0,152,"You're not bad at all."),(176,160,224,'With this!'),(192,0,152,"But let's finish this."),(192,160,208,'Freeze!'),(208,0,112,'You and this castle'),(208,160,224,'Let me go!'),(224,0,152,'can go to hell together.'),(224,160,208,'Wait!')]),
'D3/ENDING.FHT':(15,[(224,0,104,'There he is! Fire!')]),
'D2/END1.FHT':(21,[(160,0,None,"You're a man I'll never forget."),(176,0,None,'I might really fall for you...'),(192,0,None,'Wh-what is it?!')]),
'D2/END2.FHT':(17,[(160,0,None,'Goodbye, Richard.'),(176,0,None,'Just as planned.'),(192,0,None,'Stay back!')]),
'D2/END3.FHT':(17,[(160,0,None,"Stories don't always have"),(176,0,None,'a happy ending...'),(192,0,None,'Goodbye, boy...'),(208,0,None,'Wh-what?!')]),
'D3/SIREI.FHT':(5,[(0,0,136,'Richard, an emergency!'),(16,0,184,"Our president's daughter Rachel"),(32,0,184,'has been kidnapped.'),(48,0,184,'The kidnapper is Sherudo, a wicked'),(64,0,184,'heir with a castle to the northwest.'),(80,0,None,"In exchange for Rachel's life,"),(96,0,None,'he demands secret military files.'),(112,0,120,'The deadline is sunset.'),(112,128,224,"We're out of time!"),(128,0,104,'Enter his castle'),(144,0,152,'and rescue Rachel!'),(160,0,None,'The huge crime syndicate'),(176,0,None,'Wild Dog seems to be involved, too.')]),
'D3/SIRE2.FHT':(8,[(0,0,160,'Your mission: stop the weapons'),(16,0,184,'deals of the armed group Kantaris.'),(32,0,160,'Richard. Long time no see.'),(48,0,156,'Here are your new orders.'),(48,158,256,'Good luck.'),(64,0,144,'This lakeside building'),(64,160,256,'is their base.'),(80,0,168,"On the surface it's a hotel"),(96,0,156,'in the suburbs, but'),(112,0,196,"really it's their weapons factory."),(128,0,200,'This is their leader, Kantaris.'),(144,0,172,'Name, gender, details: unknown.'),(160,0,184,'Nothing but the code name'),(176,0,136,'Kantaris is known.'),(176,136,256,'But we found this:'),(192,0,196,'Kantaris is a dangerous figure'),(208,0,168,'who also dealt with Wild Dog.')]),
}
