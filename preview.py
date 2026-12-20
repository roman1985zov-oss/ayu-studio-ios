import pathlib,plistlib,json,subprocess,time,shutil
from pathlib import Path
from tempfile import TemporaryDirectory
def output(*args):
    return subprocess.check_output(args,text=True).strip()
def run(*args):
    subprocess.run(args,check=True)
sim=["xcrun","simctl"]
devices=json.loads(output(*sim,"list","devices","available","-j"))["devices"]
phones=[d for k in sorted(devices,reverse=True) if ".iOS-" in k for d in devices[k] if d["name"].startswith("iPhone")]
phone=next((d for d in phones if d["name"] in ("iPhone 17 Pro","iPhone 16 Pro","iPhone 17","iPhone 16")),phones[0])
uid=phone["udid"]
print("Test device",phone["name"],flush=True)
print(phone["name"],flush=True)
run(*sim,"bootstatus",uid,"-b")
bundle="org.example.AyuStudioPreview"
app=Path('Sample.app')
app.mkdir(exist_ok=True)
info=dict(CFBundleExecutable="Sample",CFBundleIdentifier=bundle,CFBundleName="Sample",CFBundlePackageType="APPL",CFBundleShortVersionString="1.0",CFBundleVersion="1",LSRequiresIPhoneOS=True,MinimumOSVersion="15.0",UIDeviceFamily=[1],UILaunchScreen={},UISupportedInterfaceOrientations=["UIInterfaceOrientationPortrait"])
info["UIApplicationSceneManifest"]={"UIApplicationSupportsMultipleScenes":False,"UISceneConfigurations":{"UIWindowSceneSessionRoleApplication":[{"UISceneConfigurationName":"Preview","UISceneDelegateClassName":"Sample.SampleScene"}]}}
(app/"Info.plist").write_bytes(plistlib.dumps(info))
s=Path("Ayu-iOS.patch").read_text().split('--- a/',1)[0].splitlines()
src='\n'.join(line[1:] for line in s[3:] if line.startswith('+'))
assert 'struct AyuStudio' in src
Path('Sample.swift').write_text(src+'''
@main
final class PreviewDelegate: UIResponder, UIApplicationDelegate {
}
final class SampleScene:UIResponder,UIWindowSceneDelegate {
    var window:UIWindow?
    func scene(_ scene:UIScene,willConnectTo session:UISceneSession,options connectionOptions:UIScene.ConnectionOptions) {
        guard let ws=scene as? UIWindowScene else { return }
        let win=UIWindow(windowScene:ws)
        window=win
        let defaults=UserDefaults.standard
        defaults.set(true,forKey:"ayu.snow")
        defaults.set(18.0,forKey:"ayu.density")
        let missing = ayuFontNames.filter { UIFont(name:$0,size:18) == nil }
        try? missing.joined(separator:", ").write(to: FileManager.default.urls(for:.documentDirectory,in:.userDomainMask)[0].appendingPathComponent("unavailable.txt"),atomically:true,encoding:.utf8)
        defaults.set(5.0,forKey:"ayu.flake")
        if ProcessInfo.processInfo.environment["SAMPLE_PAGE"] == "whole" {
            let vc=UIViewController()
            vc.view.backgroundColor=UIColor(red:0.07,green:0.10,blue:0.18,alpha:1)
            let layer=AyuSnowLayerView(frame:vc.view.bounds)
            layer.autoresizingMask=[.flexibleWidth,.flexibleHeight]
            vc.view.addSubview(layer)
            win.rootViewController=vc
        } else if ProcessInfo.processInfo.environment["SAMPLE_PAGE"] == "plugins" {
            let p=AyuPrefs()
            let fixture = #"{"version":1,"id":"tidy","name":"Р§РёСЃС‚С‹Р№ С‚РµРєСЃС‚","summary":"РЈР±РёСЂР°РµС‚ РґРІРѕР№РЅС‹Рµ РїСЂРѕР±РµР»С‹ Рё РїРµСЂРµРЅРѕСЃС‹.","steps":[{"op":"compact"}]}"#
            let tool = try! AyuModule.parse(Data(fixture.utf8))
            precondition(tool.transform("A    B") == "A B")
            let bad = #"{"version":1,"id":"bad","name":"Bad","summary":"","switches":{"invalid":true}}"#
            precondition((try? AyuModule.parse(Data(bad.utf8))) == nil)
            AyuModule.save([tool])
            precondition(AyuModule.read().first?.id == tool.id)
            for key in ["flash","flashCycle","gifMulti","flatSpoiler","packs"] { p.put(key,true) }
            win.rootViewController=UIHostingController(rootView:NavigationView { AyuPlugins(p:p) }.navigationViewStyle(.stack).preferredColorScheme(.dark))
        } else if let key=ProcessInfo.processInfo.environment["SAMPLE_PAGE"],let page=ayuPages.first(where:{$0.id==key}) {
            let p=AyuPrefs()
            p.preset(0)
            win.rootViewController=UIHostingController(rootView:NavigationView { AyuDetail(p:p,page:page) }.navigationViewStyle(.stack).preferredColorScheme(.dark))
        } else {
            win.rootViewController=makeAyuPanel()
        }
        win.makeKeyAndVisible()
    }
}
''')
sdk=output("xcrun","--sdk","iphonesimulator","--show-sdk-path")
run('xcrun','--sdk','iphonesimulator','swiftc','-module-name','Sample','-parse-as-library','-swift-version','5','-sdk',sdk,'-target','arm64-apple-ios15.0-simulator','Sample.swift','-o','Sample.app/Sample')
run('codesign','--force','--sign','-',str(app))
run(*sim,'install',uid,str(app))
import os
Path('samples').mkdir(exist_ok=True)
for page in ['home','plugins','snow','font','input','whole','homeAgain']:
    os.environ['SIMCTL_CHILD_SAMPLE_PAGE']=page
    run(*sim,'launch','--terminate-running-process',uid,bundle)
    time.sleep(12 if page=='home' else 5)
    run(*sim,'io',uid,'screenshot','samples/'+page+'.png')
    if page in ('snow','whole'):
        time.sleep(1)
        run(*sim,'io',uid,'screenshot','samples/'+page+'2.png')
assert Path('samples/snow.png').read_bytes()!=Path('samples/'+page+'2.png').read_bytes()
data=Path(output(*sim,"get_app_container",uid,bundle,"data"))
print("Unavailable fonts:", (data/"Documents/unavailable.txt").read_text())
assert Path("samples/whole.png").read_bytes()!=Path("samples/whole2.png").read_bytes()
shutil.make_archive('Ayu-Unsigned','zip','samples')
Path('Ayu-Unsigned.zip').rename('Ayu-Unsigned.ipa')
