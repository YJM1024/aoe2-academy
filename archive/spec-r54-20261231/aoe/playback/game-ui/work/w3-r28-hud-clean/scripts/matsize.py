from PIL import Image
import os
base = '/Users/yangjunmin/dsh-workspaces/aoe/playback/ui/extracted/materials'
names = ['BlackPanel_TL','BlackPanel_TC','BlackPanel_TR','BlackPanel_CL','BlackPanel_CC','BlackPanel_CR','BlackPanel_BL','BlackPanel_BC','BlackPanel_BR','DropDownLeftValueNormal','DropDownMidValueNormal','DropDownRightValueNormal','DropDownButtonClosedNormal','RecordedGameCheckboxUncheckedNormal','RecordedGamePreviousChapterNormal','RecordedGamePlayChapterNormal','RecordedGamePauseNormal','RecordedGamePauseActive','RecordedGameDefaultSpeedNormal','RecordedGameSpeedupForwardNormal','RecordedGameSpeedupExtraspeedupForwardNormal','MinimapFlareNormal','MinimapPlayerStatsNormal','MinimapFilterEconomyNormal','AgeBar','MultiColorTextBox']
for n in names:
    p = os.path.join(base, n + '.png')
    if os.path.exists(p):
        im = Image.open(p)
        print('%-45s %s %s' % (n, im.size, im.mode))
    else:
        print('%-45s MISSING' % n)
