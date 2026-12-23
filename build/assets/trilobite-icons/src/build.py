import os,shutil,subprocess,glob
T='Trilobite';ROOT='out/'+T
shutil.rmtree('out',ignore_errors=True)
A={
'menu':('apps','start-here distributor-logo xfce4-whiskermenu org.xfce.panel.whiskermenu org.xfce.panel.applicationsmenu xfce4-panel-menu org.xfce.about computer gnome-dev-computer avatar-default'),
'browser':('apps','web-browser internet-web-browser org.xfce.webbrowser xfce4-web-browser firefox firefox-esr chromium falkon org.kde.falkon applications-internet'),
'files':('apps','system-file-manager file-manager org.xfce.thunar org.xfce.filemanager thunar Thunar'),
'terminal':('apps','utilities-terminal terminal org.xfce.terminal org.xfce.terminalemulator xfce4-terminal applications-development'),
'editor':('apps','accessories-text-editor text-editor org.xfce.mousepad mousepad applications-office'),
'settings':('apps','preferences-system preferences-desktop org.xfce.settings.manager xfce4-settings-manager'),
'finder':('apps','system-search org.xfce.appfinder xfce4-appfinder org.xfce.panel.launcher applications-other'),
'software':('apps','system-software-install system-software-update software-store synaptic org.gnome.Software applications-games'),
'monitor':('apps','utilities-system-monitor org.xfce.taskmanager xfce4-taskmanager'),
'images':('apps','image-viewer multimedia-photo-viewer org.xfce.ristretto ristretto applications-graphics'),
'music':('apps','multimedia-audio-player audio-player audacious applications-multimedia'),
'video':('apps','multimedia-video-player video-player org.xfce.parole parole'),
'calculator':('apps','accessories-calculator org.gnome.Calculator galculator applications-accessories applications-utilities'),
'archive':('apps','file-roller utilities-file-archiver org.gnome.FileRoller xarchiver engrampa'),
'screenshot':('apps','applets-screenshooter org.xfce.screenshooter xfce4-screenshooter'),
'help':('apps','help-browser system-help'),
'lock':('actions','system-lock-screen xfsm-lock org.xfce.screensaver preferences-desktop-screensaver'),
'power':('actions','system-shutdown xfsm-shutdown gnome-shutdown'),
'folder':('places','folder inode-directory gnome-fs-directory org.xfce.panel.directorymenu'),
'folder-home':('places','user-home folder-home gnome-fs-home go-home'),
'folder-documents':('places','folder-documents'),
'folder-download':('places','folder-download folder-downloads'),
'folder-pictures':('places','folder-pictures folder-images'),
'folder-music':('places','folder-music folder-sound'),
'folder-videos':('places','folder-videos folder-video'),
'folder-public':('places','folder-publicshare'),
'folder-templates':('places','folder-templates'),
'folder-favorites':('places','user-bookmarks folder-favorites'),
'recent':('actions','document-open-recent folder-recent'),
'logout':('actions','system-log-out xfsm-logout'),
'reboot':('actions','system-reboot xfsm-reboot'),
'suspend':('actions','system-suspend xfsm-suspend'),
'folder-desktop':('places','user-desktop gnome-fs-desktop org.xfce.panel.showdesktop'),
'trash':('places','user-trash gnome-stock-trash'),
'trashfull':('places','user-trash-full gnome-stock-trash-full'),
'drive':('devices','drive-harddisk drive-harddisk-system gnome-dev-harddisk applications-system'),
'usb':('devices','drive-removable-media drive-removable-media-usb media-removable drive-harddisk-usb'),
}
# Panel icons. The panel asks for some of these by their "-symbolic" names, which GTK would paint one flat colour
# if they were SVG, so those names are only made as PNG.
def sym(names): return ' '.join(f'{n} {n}-symbolic' for n in names.split())
P={
'wifi-0':sym('nm-signal-00 nm-signal-00-secure network-wireless-signal-none'),
'wifi-1':sym('nm-signal-25 nm-signal-25-secure network-wireless-signal-weak'),
'wifi-2':sym('nm-signal-50 nm-signal-50-secure network-wireless-signal-ok'),
'wifi-3':sym('nm-signal-75 nm-signal-75-secure network-wireless-signal-good'),
'wifi-4':sym('nm-signal-100 nm-signal-100-secure nm-device-wireless network-wireless-signal-excellent network-wireless network-wireless-connected'),
'wifi-off':sym('nm-no-connection network-offline network-wireless-offline network-wireless-disabled'),
'cable':sym('nm-device-wired nm-device-wired-secure network-wired network-transmit-receive network-idle'),
'cable-off':sym('network-wired-disconnected network-wired-offline'),
'sound-muted':sym('audio-volume-muted'),'sound-low':sym('audio-volume-low'),
'sound-medium':sym('audio-volume-medium'),'sound-high':sym('audio-volume-high multimedia-volume-control'),
'battery-missing':sym('battery-missing'),
'plug':sym('ac-adapter'),
'bluetooth':sym('blueman-tray blueman bluetooth bluetooth-active preferences-system-bluetooth'),
'bluetooth-active':sym('blueman-active'),
'bluetooth-off':sym('blueman-disabled bluetooth-disabled bluetooth-disconnected'),
}
for i in range(7):  # nm-applet has 3 stages of 11 frames, and 14 frames for a VPN
    P[f'wifi-busy-{i+1}']=' '.join([f'nm-stage{s:02}-connecting{f:02}' for s in (1,2,3) for f in range(1,12) if (f-1)*7//11==i]+[f'nm-vpn-connecting{f:02}' for f in range(1,15) if (f-1)//2==i])
WORDS=[['empty'],['caution'],['low'],[],['good'],['full']]
for n in range(6):
    lv=[f'level-{q}' for q in range(0,101,10) if (q+10)//20==n]
    P[f'battery-{n}']=sym(' '.join('battery-'+x for x in lv+WORDS[n]))
    P[f'battery-{n}-charging']=sym(' '.join(f'battery-{x}-charging' for x in lv+WORDS[n]))
P['battery-5']+=' '+sym('battery-level-100-charged battery-full-charged battery')
M={
'file-text':'text-x-generic text-plain text-x-preview text-x-generic-template text-markdown application-rtf',
'file-generic':'application-x-generic application-octet-stream unknown',
'file-image':'image-x-generic',
'file-audio':'audio-x-generic',
'file-video':'video-x-generic',
'file-package':'package-x-generic application-zip application-x-tar application-x-compressed-tar application-vnd.debian.binary-package application-x-cd-image application-x-iso9660-image',
'file-web':'text-html application-xhtml+xml',
'file-script':'text-x-script application-x-shellscript text-x-python text-x-python3 application-javascript text-javascript application-json text-css text-xml application-xml',
'file-program':'application-x-executable application-x-sharedlib application-x-firmware application-x-addon application-x-desktop',
'file-font':'font-x-generic',
'file-document':'x-office-document x-office-document-template',
'file-sheet':'x-office-spreadsheet x-office-spreadsheet-template text-csv',
'file-slides':'x-office-presentation x-office-presentation-template',
'file-drawing':'x-office-drawing x-office-drawing-template',
'file-pdf':'application-pdf',
'file-key':'application-certificate application-pgp-keys application-pgp-signature',
}
A.update({k:('status',v) for k,v in P.items()});A.update({k:('mimetypes',v) for k,v in M.items()})
FIX=[16,22,24,32,48,64,128];dirs=[]
for name,(ctx,al) in A.items():
    main,*rest=al.split()
    for s in FIX+['scalable-small','scalable']:
        small=s=='scalable-small' or (isinstance(s,int) and s<=32)
        d=f'{ROOT}/{s}x{s}/{ctx}' if isinstance(s,int) else f'{ROOT}/{s}/{ctx}'
        os.makedirs(d,exist_ok=True); src=f'svg/{"S" if small else "L"}/{name}.svg'
        if isinstance(s,int): ext='png'; subprocess.run(['rsvg-convert','-w',str(s),'-h',str(s),src,'-o',f'{d}/{main}.png'],check=True)
        else: ext='svg'; shutil.copy(src,f'{d}/{main}.svg')
        for r in rest:
            if ext=='svg' and r.endswith('-symbolic'): continue
            os.symlink(f'{main}.{ext}',f'{d}/{r}.{ext}')
C={'apps':'Applications','places':'Places','devices':'Devices','actions':'Actions','status':'Status','mimetypes':'MimeTypes'}
sec=[]
for s in FIX+['scalable-small','scalable']:
    for c,l in C.items():
        p=f'{s}x{s}/{c}' if isinstance(s,int) else f'{s}/{c}'
        dirs.append(p)
        b=f'\n[{p}]\nContext={l}\n'
        b+= f'Size={s}\nType=Fixed\n' if isinstance(s,int) else ('Size=24\nMinSize=16\nMaxSize=39\nType=Scalable\n' if s=='scalable-small' else 'Size=128\nMinSize=40\nMaxSize=512\nType=Scalable\n')
        sec.append(b)
open(ROOT+'/index.theme','w').write('[Icon Theme]\nName=Trilobite\nComment=Fossil icons for Trilobite OS\nInherits=Adwaita,AdwaitaLegacy,hicolor\nExample=start-here\n\nDirectories='+','.join(dirs)+'\n'+''.join(sec))
open(ROOT+'/README.md','w').write('''# Trilobite icons

Fossil icons for Trilobite OS (Debian + XFCE). Apps, folders, drives, file types and the panel's Wi-Fi, sound,
battery and Bluetooth icons, each at 16 to 128 px plus SVG.

## Install

For one user:

    mkdir -p ~/.local/share/icons
    tar -xzf Trilobite-icons.tar.gz -C ~/.local/share/icons
    xfconf-query -c xsettings -p /Net/IconThemeName -s Trilobite

In the OS image, for everyone (as root):

    tar -xzf Trilobite-icons.tar.gz -C /usr/share/icons
    gtk-update-icon-cache /usr/share/icons/Trilobite

Then set it as the default in `/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml`:

    <property name="Net" type="empty">
      <property name="IconThemeName" type="string" value="Trilobite"/>
    </property>

For the start button, pick the icon named `trilobite-logo` in the menu's properties.

Any app without its own icon here falls back to elementary-xfce, then Adwaita, so ship one of those too
(Debian packages `elementary-xfce-icon-theme` and `adwaita-icon-theme`).
''')
subprocess.run(['tar','-czf','Trilobite-icons.tar.gz','-C','out',T],check=True)
import json;json.dump({k:v[1].split() for k,v in A.items()},open('names.json','w'))
print(sum(len(v[1].split()) for v in A.values()),'names')
