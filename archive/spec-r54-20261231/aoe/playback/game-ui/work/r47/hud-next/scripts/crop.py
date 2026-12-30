from PIL import Image

for name, out in [('18-late-selected-barracks-world494s', 'ref18-cmd-panel'), ('17-mid-under-attack-world404s', 'ref17-cmd-panel')]:
    im = Image.open('/Users/yangjunmin/dsh-workspaces/aoe/playback/reference/game/' + name + '.png')
    print(name, im.size)
    im.crop((180, 840, 980, 1080)).resize((1600, 480)).save('results/' + out + '.png')
