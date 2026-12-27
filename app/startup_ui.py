"""Dedicated native launch selector with a last-resort message-box fallback."""
import base64
import json
import os
import subprocess
from pathlib import Path

MODES=('native','app','browser','exit')
VERSION=json.loads((Path(__file__).resolve().parent/'version.json').read_text('utf-8'))['version']

def fallback_choose(language='vi'):
    import ctypes
    en=language=='en'
    text=('Open ChordStudio\n\nYes: WebView2\nNo: default browser\nCancel: standalone window or exit.' if en else 'Mở ChordStudio\n\nYes: WebView2\nNo: trình duyệt mặc định\nCancel: cửa sổ độc lập hoặc thoát.')
    result=ctypes.windll.user32.MessageBoxW(None,text,'ChordStudio',0x23)
    if result==6:return 'native'
    if result==7:return 'browser'
    if result!=2:return 'exit'
    again='Open standalone Edge/Chrome window?' if en else 'Mở cửa sổ Edge/Chrome độc lập?'
    return 'app' if ctypes.windll.user32.MessageBoxW(None,again,'ChordStudio',0x24)==6 else 'exit'

def strings(lang):
    if lang=='en':return ('Open your studio','Choose how to open ChordStudio. Your songs and models stay on this PC.', 'ChordStudio window','WebView2 · Experimental. No browser tabs or address bar.', 'Standalone window','Recommended · Edge / Chrome, separate app profile.', 'Default browser','Open in a normal tab in your preferred browser.', 'Cancel','Choose a mode on every launch.')
    return ('Mở không gian âm nhạc','Chọn cách mở ChordStudio. Bài hát và model vẫn nằm trên máy bạn.','Cửa sổ ChordStudio','WebView2 · Thử nghiệm. Không tab, không thanh địa chỉ.','Cửa sổ độc lập','Khuyên dùng · Edge / Chrome với hồ sơ app riêng.','Trình duyệt mặc định','Mở một tab trong trình duyệt bạn đang sử dụng.','Thoát','Có thể chọn lại mỗi lần mở ứng dụng.')

def psquote(s):return "'"+s.replace("'","''")+"'"

def run_ps(script):
    exe=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
    encoded=base64.b64encode(script.encode('utf-16-le')).decode('ascii')
    p=subprocess.run([str(exe),'-NoLogo','-NoProfile','-STA','-EncodedCommand',encoded],capture_output=True,text=True,encoding='utf-8',errors='replace',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),env={**os.environ,'CHORDSTUDIO_CHOOSER_ICON':str(Path(__file__).resolve().parent/'web'/'favicon.ico'),'CHORDSTUDIO_CHOOSER_MARK':str(Path(__file__).resolve().parent/'web'/'favicon.png'),'CHORDSTUDIO_VERSION':VERSION})
    modes=[v.strip().split(':',1) for v in p.stdout.splitlines() if v.strip().split(':',1)[0] in MODES]
    if p.returncode or not modes:raise RuntimeError((p.stderr or p.stdout or 'No dialog result')[-1500:])
    result=modes[-1]
    return result[0], result[1] if len(result)==2 and result[1] in ('vi','en') else None

def winforms_script(lang):
    title,desc,native,native_desc,app,app_desc,browser,browser_desc,exit_label,footer=strings(lang)
    # Both languages are embedded; update controls in place without losing mode.
    def values(language):
        a=strings(language)
        return [a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8], 'Choose on each launch.' if language=='en' else 'Chọn lại mỗi lần mở.', 'Open ChordStudio' if language=='en' else 'Mở ChordStudio']
    localization=';'.join('$'+language+'=@('+','.join(map(psquote,values(language)))+')' for language in ('vi','en'))
    return '''$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()
function Color($hex) { [System.Drawing.ColorTranslator]::FromHtml($hex) }
$f=New-Object System.Windows.Forms.Form
$f.Text='ChordStudio '+$env:CHORDSTUDIO_VERSION; $f.StartPosition='CenterScreen'; $f.ClientSize=New-Object System.Drawing.Size(556,435)
$f.AutoScaleDimensions=New-Object System.Drawing.SizeF(96,96);$f.AutoScaleMode='Dpi';$f.FormBorderStyle='FixedDialog';$f.MaximizeBox=$false;$f.MinimizeBox=$false;$f.BackColor=Color '#1A1C20';$f.ForeColor=Color '#F3F0EB';$f.Font=New-Object System.Drawing.Font('Segoe UI',10)
$icon=$null;try{$icon=[System.Drawing.Icon]::new($env:CHORDSTUDIO_CHOOSER_ICON,32,32);$f.Icon=$icon}catch{}
function Label($text,$x,$y,$w,$h,$sz,$ink,$bold) {
 $l=New-Object System.Windows.Forms.Label;$l.Text=$text;$l.SetBounds($x,$y,$w,$h);$l.ForeColor=Color $ink
 $style=if($bold){[System.Drawing.FontStyle]::Bold}else{[System.Drawing.FontStyle]::Regular}
 $l.Font=New-Object System.Drawing.Font('Segoe UI',$sz,$style);$f.Controls.Add($l);return $l
}
$mark=New-Object System.Windows.Forms.PictureBox;$mark.SetBounds(24,22,42,42);$mark.SizeMode='Zoom';try{$src=[System.Drawing.Image]::FromFile($env:CHORDSTUDIO_CHOOSER_MARK);$mark.Image=[System.Drawing.Bitmap]::new($src);$src.Dispose()}catch{};$f.Controls.Add($mark)
[void](Label 'ChordStudio' 78 19 320 30 18 '#F3F0EB' $true)
[void](Label $env:CHORDSTUDIO_VERSION 79 48 440 19 9 '#ADB5BE' $false)
$heading=Label '''+psquote(title)+''' 24 88 508 32 18 '#F3F0EB' $true
$description=Label '''+psquote(desc)+''' 25 122 504 39 9.5 '#ADB5BE' $false
$script:choice='exit'
function Mode($caption,$detail,$mode,$y) {
 $r=New-Object System.Windows.Forms.RadioButton;$r.Text=$caption;$r.Tag=$mode;$r.SetBounds(28,$y,495,27);$r.Font=New-Object System.Drawing.Font('Segoe UI',11,[System.Drawing.FontStyle]::Bold);$r.ForeColor=Color '#F3F0EB';$r.Cursor=[System.Windows.Forms.Cursors]::Hand;$r.UseVisualStyleBackColor=$false;$f.Controls.Add($r)
 $l=Label $detail 51 ($y+27) 477 31 9.2 '#ADB5BE' $false;$l.Cursor=[System.Windows.Forms.Cursors]::Hand;$r.AccessibleDescription=$detail;$r.Tag=$l;$l.Tag=$r;$l.Add_Click({param($sender,$eventArgs) $sender.Tag.Checked=$true;$sender.Tag.Focus()});return $r
}
$app=Mode '''+psquote(app)+" "+psquote(app_desc)+''' 'app' 165
$native=Mode '''+psquote(native)+" "+psquote(native_desc)+''' 'native' 229
$browser=Mode '''+psquote(browser)+" "+psquote(browser_desc)+''' 'browser' 293
$app.Checked=$true
$line=New-Object System.Windows.Forms.Panel;$line.SetBounds(24,357,508,1);$line.BackColor=Color '#383B41';$f.Controls.Add($line)
function Action($text,$x,$width,$bg,$fg) {
 $b=New-Object System.Windows.Forms.Button;$b.Text=$text;$b.SetBounds($x,377,$width,38);$b.FlatStyle='Flat';$b.FlatAppearance.BorderSize=0;$b.BackColor=Color $bg;$b.ForeColor=Color $fg;$b.Font=New-Object System.Drawing.Font('Segoe UI',10,[System.Drawing.FontStyle]::Bold);$b.Cursor=[System.Windows.Forms.Cursors]::Hand;$f.Controls.Add($b);return $b
}
$open=Action '''+psquote('Mở ChordStudio' if lang!='en' else 'Open ChordStudio')+''' 355 177 '#F2BB7F' '#241A10'
$open.Add_Click({if($native.Checked){$script:choice='native'}elseif($browser.Checked){$script:choice='browser'}else{$script:choice='app'};$f.Close()})
$cancel=Action '''+psquote(exit_label)+''' 249 96 '#30343A' '#F3F0EB';$cancel.Add_Click({$f.Close()})
$footer=Label '''+psquote('Chọn lại mỗi lần mở.' if lang!='en' else 'Choose on each launch.')+''' 25 385 215 35 8.5 '#ADB5BE' $false
$script:lang='''+psquote(lang)+'''
'''+localization+'''
$language=New-Object System.Windows.Forms.ComboBox;$language.DropDownStyle='DropDownList';$language.SetBounds(416,28,115,30);$language.BackColor=Color '#30343A';$language.ForeColor=Color '#F3F0EB';$language.AccessibleName='Language / Ngon ngu';[void]$language.Items.Add('Tiếng Việt');[void]$language.Items.Add('English');$f.Controls.Add($language)
function ApplyLanguage {
 $script:lang=if($language.SelectedIndex -eq 1){'en'}else{'vi'}
 $v=if($script:lang -eq 'en'){$en}else{$vi}
 $heading.Text=$v[0];$description.Text=$v[1];$native.Text=$v[2];$native.Tag.Text=$v[3];$native.AccessibleDescription=$v[3];$app.Text=$v[4];$app.Tag.Text=$v[5];$app.AccessibleDescription=$v[5];$browser.Text=$v[6];$browser.Tag.Text=$v[7];$browser.AccessibleDescription=$v[7];$cancel.Text=$v[8];$footer.Text=$v[9];$open.Text=$v[10]
}
$language.Add_SelectedIndexChanged({ApplyLanguage});$language.SelectedIndex=if($script:lang -eq 'en'){1}else{0}
$f.CancelButton=$cancel;$f.AcceptButton=$open;$f.Add_Shown({$app.Focus()})
[void]$f.ShowDialog();[Console]::WriteLine($script:choice+':'+$script:lang)
if($mark.Image){$mark.Image.Dispose()};$f.Dispose();if($icon){$icon.Dispose()}
'''

def soft_chooser(lang):
    """WPF cards with the same mode and language protocol as the fallback."""
    cards = ''.join(f"""
      <RadioButton Name="{key}" GroupName="modes" Margin="0,4">
        <StackPanel>
          <TextBlock Name="{key}Title" FontSize="15" FontWeight="SemiBold"/>
          <TextBlock Name="{key}Detail" Foreground="#BCC1CB" FontSize="12" Margin="0,4,0,0" TextWrapping="Wrap"/>
        </StackPanel>
      </RadioButton>""" for key in ('app','native','browser'))
    labels = []
    for language in ('vi','en'):
        values = (*strings(language), 'Open ChordStudio' if language=='en' else 'Mở ChordStudio')
        labels.append('$'+language+'=@('+','.join(map(psquote,values))+')')
    return """$ErrorActionPreference='Stop'
Add-Type -AssemblyName PresentationFramework
[xml]$markup=@'
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
 Title="ChordStudio" Width="542" SizeToContent="Height" WindowStartupLocation="CenterScreen"
 ResizeMode="NoResize" FontFamily="Segoe UI" Foreground="#F6F2EC" Background="#1B1E23">
 <Window.Resources>
  <Style TargetType="RadioButton">
   <Setter Property="Foreground" Value="#F6F2EC"/>
   <Setter Property="Cursor" Value="Hand"/>
   <Setter Property="Template">
    <Setter.Value>
     <ControlTemplate TargetType="RadioButton">
      <Border Name="tile" CornerRadius="16" Padding="15,11" Background="#282D34" BorderBrush="#383E47" BorderThickness="1">
       <DockPanel>
        <Border Name="dot" Width="16" Height="16" CornerRadius="8" BorderThickness="2" BorderBrush="#828D9C" Margin="0,0,14,0"/>
        <ContentPresenter/>
       </DockPanel>
      </Border>
      <ControlTemplate.Triggers>
       <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="tile" Property="Background" Value="#353C46"/></Trigger>
       <Trigger Property="IsChecked" Value="True">
        <Setter TargetName="tile" Property="BorderBrush" Value="#ECB36F"/>
        <Setter TargetName="tile" Property="Background" Value="#393027"/>
        <Setter TargetName="dot" Property="Background" Value="#F1B46C"/>
        <Setter TargetName="dot" Property="BorderBrush" Value="#F1B46C"/>
       </Trigger>
       <Trigger Property="IsKeyboardFocused" Value="True"><Setter TargetName="tile" Property="BorderBrush" Value="#FFF1D9"/></Trigger>
       <Trigger Property="IsPressed" Value="True"><Setter TargetName="tile" Property="Opacity" Value=".75"/></Trigger>
      </ControlTemplate.Triggers>
     </ControlTemplate>
    </Setter.Value>
   </Setter>
  </Style>
  <Style TargetType="Button">
   <Setter Property="Cursor" Value="Hand"/>
   <Setter Property="Foreground" Value="#F6F2EC"/>
   <Setter Property="Background" Value="#323842"/>
   <Setter Property="FontWeight" Value="SemiBold"/>
   <Setter Property="Template">
    <Setter.Value>
     <ControlTemplate TargetType="Button">
      <Border Name="pill" CornerRadius="14" Background="{TemplateBinding Background}" Padding="16,9">
       <ContentPresenter HorizontalAlignment="Center"/>
      </Border>
      <ControlTemplate.Triggers>
       <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="pill" Property="Opacity" Value=".86"/></Trigger>
       <Trigger Property="IsPressed" Value="True"><Setter TargetName="pill" Property="Opacity" Value=".65"/></Trigger>
      </ControlTemplate.Triggers>
     </ControlTemplate>
    </Setter.Value>
   </Setter>
  </Style>
 </Window.Resources>
 <StackPanel Margin="24">
  <DockPanel>
   <Image Name="mark" Width="38" Height="38" Margin="0,0,12,0"/>
   <Button Name="language" DockPanel.Dock="Right"/>
   <TextBlock Name="brand" FontSize="17" FontWeight="SemiBold" VerticalAlignment="Center"/>
  </DockPanel>
  <TextBlock Name="heading" FontSize="23" FontWeight="SemiBold" Margin="0,20,0,4"/>
  <TextBlock Name="description" TextWrapping="Wrap" Foreground="#BCC1CB" Margin="0,0,0,12"/>
"""+cards+"""
  <DockPanel Margin="0,18,0,0">
   <Button Name="launch" DockPanel.Dock="Right" IsDefault="True" Background="#F1B46C" Foreground="#221910"/>
   <Button Name="cancel" DockPanel.Dock="Right" IsCancel="True" Margin="8,0"/>
   <TextBlock Name="footer" Foreground="#BCC1CB" VerticalAlignment="Center" TextWrapping="Wrap" FontSize="11"/>
  </DockPanel>
 </StackPanel>
</Window>
'@
$w=[Windows.Markup.XamlReader]::Load([System.Xml.XmlNodeReader]::new($markup))
$w.FindName('brand').Text='ChordStudio  '+$env:CHORDSTUDIO_VERSION
try {
 $w.Icon=[Windows.Media.Imaging.BitmapFrame]::Create([uri]$env:CHORDSTUDIO_CHOOSER_ICON)
 $w.FindName('mark').Source=[Windows.Media.Imaging.BitmapImage]::new([uri]$env:CHORDSTUDIO_CHOOSER_MARK)
} catch {}
$script:choice='exit'
$script:lang="""+psquote('en' if lang=='en' else 'vi')+'\n'+'\n'.join(labels)+"""
function UpdateLabels {
 $v=if($script:lang -eq 'en'){$en}else{$vi}
 $names=@('heading','description','nativeTitle','nativeDetail','appTitle','appDetail','browserTitle','browserDetail')
 for($i=0;$i -lt $names.Count;$i++){$w.FindName($names[$i]).Text=$v[$i]}
 $w.FindName('cancel').Content=$v[8]
 $w.FindName('footer').Text=$v[9]
 $w.FindName('launch').Content=$v[10]
 $w.FindName('language').Content=if($script:lang -eq 'en'){'Tiếng Việt'}else{'English'}
}
UpdateLabels
$w.FindName('language').Add_Click({
 $script:lang=if($script:lang -eq 'en'){'vi'}else{'en'}
 UpdateLabels
})
$w.FindName('app').IsChecked=$true
$w.FindName('launch').Add_Click({
 foreach($key in 'app','native','browser'){if($w.FindName($key).IsChecked){$script:choice=$key}}
 $w.Close()
})
if([Windows.SystemParameters]::ClientAreaAnimation){
 $w.Add_Loaded({
  $fade=[Windows.Media.Animation.DoubleAnimation]::new(0.35,1.0,[Windows.Duration]::new([TimeSpan]::FromMilliseconds(220)))
  $w.Content.BeginAnimation([Windows.UIElement]::OpacityProperty,$fade)
 })
}
[void]$w.ShowDialog()
[Console]::WriteLine($script:choice+':'+$script:lang)
"""


def choose(home):
    if os.name!='nt':return 'app'
    try:lang=json.loads((Path(home)/'data'/'desktop-settings.json').read_text('utf-8')).get('language','vi')
    except (OSError,ValueError,AttributeError):lang='vi'
    try:
        try:
            mode,selected=run_ps(soft_chooser(lang))
        except (OSError,RuntimeError) as error:
            print('WPF chooser unavailable:',error,flush=True)
            mode,selected=run_ps(winforms_script(lang))
        if selected and mode!='exit':save_language(home,selected)
        return mode
    except (OSError,RuntimeError) as e:print('Dedicated startup chooser unavailable:',e,flush=True)
    # Last resort only: preserve the choice instead of silently launching Edge.
    return fallback_choose(lang)


def save_language(home,language):
    if language not in ('en','vi'):return
    pref=Path(home)/'data'/'desktop-settings.json'
    try:
        try:data=json.loads(pref.read_text('utf-8'))
        except (OSError,ValueError):data={}
        if not isinstance(data,dict):data={}
        data['language']=language
        pref.parent.mkdir(parents=True,exist_ok=True)
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=pref.parent,delete=False) as tmp:
            json.dump(data,tmp);name=tmp.name
        try:os.replace(name,pref)
        finally:Path(name).unlink(missing_ok=True)
    except OSError as e:print('Could not save startup language:',e,flush=True)
