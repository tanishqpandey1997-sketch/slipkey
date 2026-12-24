// Slipkey for Mac. Shows the same four tools from files inside the app, and checks a copied command from anywhere.
import Cocoa
import WebKit
import Carbon.HIToolbox

let web = Bundle.main.resourceURL!.appendingPathComponent("web")
let types = ["html":"text/html","js":"text/javascript","css":"text/css","svg":"image/svg+xml","png":"image/png","webmanifest":"application/manifest+json"]

final class Files: NSObject, WKURLSchemeHandler {   // slipkey://app/… → files in the app, nothing else
    func webView(_ w: WKWebView, start t: WKURLSchemeTask) {
        let u = t.request.url!, name = u.path.isEmpty || u.path == "/" ? "index.html" : String(u.path.dropFirst())
        let f = web.appendingPathComponent(name).standardizedFileURL
        guard f.path.hasPrefix(web.standardizedFileURL.path + "/"), let d = try? Data(contentsOf: f) else { t.didFailWithError(URLError(.fileDoesNotExist)); return }
        t.didReceive(HTTPURLResponse(url: u, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: ["Content-Type": (types[f.pathExtension] ?? "application/octet-stream") + "; charset=utf-8", "Content-Length": "\(d.count)"])!)
        t.didReceive(d); t.didFinish()
    }
    func webView(_ w: WKWebView, stop t: WKURLSchemeTask) {}
}

final class App: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKScriptMessageHandler {
    var win: NSWindow!, view: WKWebView!, item: NSStatusItem!, ready = false, waiting: String?
    // page tweaks that only make sense in a Mac window
    let tweak = """
    Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:t=>{webkit.messageHandlers.copy.postMessage(t);return Promise.resolve()}}});
    addEventListener('DOMContentLoaded',()=>{document.documentElement.classList.add('mac');document.querySelector('.logo').href='#';document.querySelector('.priv').textContent='Nothing you type leaves this Mac.'});
    window.slipCheck=v=>{const f=()=>{const t=document.getElementById('t');t.value=v;t.dispatchEvent(new Event('input'));setTimeout(()=>document.getElementById('o').scrollIntoView({block:'center'}),320)};if(location.hash==='#script')f();else{addEventListener('hashchange',()=>setTimeout(f,30),{once:true});location.hash='script'}};
    """
    func applicationDidFinishLaunching(_ n: Notification) {
        let c = WKWebViewConfiguration(); c.setURLSchemeHandler(Files(), forURLScheme: "slipkey")
        c.userContentController.addUserScript(WKUserScript(source: tweak, injectionTime: .atDocumentStart, forMainFrameOnly: true)); c.userContentController.add(self, name: "copy")
        view = WKWebView(frame: .zero, configuration: c); view.navigationDelegate = self; view.underPageBackgroundColor = NSColor(red: 0xf6/255, green: 0xf5/255, blue: 0xf4/255, alpha: 1)
        win = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1160, height: 780), styleMask: [.titled, .closable, .miniaturizable, .resizable, .fullSizeContentView], backing: .buffered, defer: false)
        win.title = "Slipkey"; win.titleVisibility = .hidden; win.titlebarAppearsTransparent = true; win.minSize = NSSize(width: 420, height: 560); win.isReleasedWhenClosed = false
        win.appearance = NSAppearance(named: .aqua); win.backgroundColor = view.underPageBackgroundColor; win.contentView = view; win.center(); win.setFrameAutosaveName("main")
        menus(); statusItem(); hotKey(); NSApp.servicesProvider = self
        view.load(URLRequest(url: URL(string: "slipkey://app/index.html")!)); show()
    }
    func show() { win.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true) }
    func applicationShouldHandleReopen(_ a: NSApplication, hasVisibleWindows v: Bool) -> Bool { show(); return true }
    func applicationSupportsSecureRestorableState(_ a: NSApplication) -> Bool { true }
    func userContentController(_ u: WKUserContentController, didReceive m: WKScriptMessage) { if let s = m.body as? String { NSPasteboard.general.clearContents(); NSPasteboard.general.setString(s, forType: .string) } }

    // links: tools stay here, sources open in the browser, the keypad file can be saved
    func webView(_ w: WKWebView, decidePolicyFor a: WKNavigationAction, decisionHandler d: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let u = a.request.url else { return d(.cancel) }
        if u.scheme != "slipkey" { if u.scheme == "https" { NSWorkspace.shared.open(u) }; return d(.cancel) }
        if u.lastPathComponent == "slip-pad.js" { d(.cancel); let p = NSSavePanel(); p.nameFieldStringValue = "slip-pad.js"
            p.beginSheetModal(for: win) { if $0 == .OK, let t = p.url { try? Data(contentsOf: web.appendingPathComponent("slip-pad.js")).write(to: t) } }; return }
        d(.allow)
    }
    func webView(_ w: WKWebView, didFailProvisionalNavigation n: WKNavigation!, withError e: Error) { print("FAIL", e) }
    func webViewWebContentProcessDidTerminate(_ w: WKWebView) { ready = false; w.reload() }
    func webView(_ w: WKWebView, didFinish n: WKNavigation!) { ready = true; if let s = waiting { waiting = nil; check(s) }
        #if TEST
        test()
        #endif
    }

    // check text: from the menu bar, the shortcut, or Services in any app
    func check(_ s: String) {
        show(); guard ready else { waiting = s; return }
        let j = String(data: try! JSONSerialization.data(withJSONObject: [String(s.prefix(200_000))]), encoding: .utf8)!
        view.evaluateJavaScript("slipCheck(\(j)[0]);1")
    }
    @objc func checkCopied() {
        if let s = NSPasteboard.general.string(forType: .string), !s.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { return check(s) }
        show(); let a = NSAlert(); a.messageText = "Nothing copied yet"; a.informativeText = "Copy the command your AI wants to run, then try again."; a.beginSheetModal(for: win)
    }
    @objc func checkService(_ p: NSPasteboard, userData: String, error: AutoreleasingUnsafeMutablePointer<NSString>) { if let s = p.string(forType: .string) { check(s) } }
    @objc func layer(_ i: NSMenuItem) { show(); view.evaluateJavaScript("location.hash='\(["", "watch", "guess", "voice", "script"][i.tag])';1") }
    @objc func openMain() { show() }

    func hotKey() {   // Control + Option + K
        var spec = EventTypeSpec(eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyPressed)), ref: EventHotKeyRef?
        InstallEventHandler(GetApplicationEventTarget(), { _, _, _ in DispatchQueue.main.async { (NSApp.delegate as! App).checkCopied() }; return noErr }, 1, &spec, nil, nil)
        let r = RegisterEventHotKey(UInt32(kVK_ANSI_K), UInt32(controlKey | optionKey), EventHotKeyID(signature: 0x534c4950, id: 1), GetApplicationEventTarget(), 0, &ref)
        if r != noErr { NSLog("Slipkey: shortcut is taken by another app") }
        #if TEST
        print("shortcut registered:", r == noErr)
        #endif
    }
    func add(_ m: NSMenu, _ t: String, _ a: Selector?, _ k: String = "", _ mod: NSEvent.ModifierFlags = .command, own: Bool = false, tag: Int = 0) { let i = NSMenuItem(title: t, action: a, keyEquivalent: k); i.keyEquivalentModifierMask = mod; i.tag = tag; if own { i.target = self }; m.addItem(i) }
    func statusItem() {
        item = NSStatusBar.system.statusItem(withLength: NSStatusItem.squareLength)
        let g = NSImage(contentsOf: Bundle.main.resourceURL!.appendingPathComponent("menu.svg"))!; g.size = NSSize(width: 17, height: 17); g.isTemplate = true; item.button!.image = g; item.button!.setAccessibilityLabel("Slipkey")
        let m = NSMenu(); add(m, "Check Copied Command", #selector(checkCopied), "k", [.control, .option], own: true); m.addItem(.separator()); add(m, "Open Slipkey", #selector(openMain), own: true); add(m, "Quit Slipkey", #selector(NSApplication.terminate(_:))); item.menu = m
    }
    func menus() {
        let bar = NSMenu(); func sub(_ t: String) -> NSMenu { let i = NSMenuItem(), m = NSMenu(title: t); i.submenu = m; bar.addItem(i); return m }
        let a = sub("Slipkey"); add(a, "About Slipkey", #selector(NSApplication.orderFrontStandardAboutPanel(_:))); a.addItem(.separator()); add(a, "Hide Slipkey", #selector(NSApplication.hide(_:)), "h"); add(a, "Quit Slipkey", #selector(NSApplication.terminate(_:)), "q")
        let e = sub("Edit"); add(e, "Undo", Selector(("undo:")), "z"); add(e, "Redo", Selector(("redo:")), "z", [.command, .shift]); e.addItem(.separator()); add(e, "Cut", #selector(NSText.cut(_:)), "x"); add(e, "Copy", #selector(NSText.copy(_:)), "c"); add(e, "Paste", #selector(NSText.paste(_:)), "v"); add(e, "Select All", #selector(NSText.selectAll(_:)), "a")
        let l = sub("Layers"); for (i, t) in ["Overview", "Moving Keys", "Code Check", "Safe Word", "Script Check"].enumerated() { add(l, t, #selector(layer(_:)), "\(i)", own: true, tag: i) }; l.addItem(.separator()); add(l, "Check Copied Command", #selector(checkCopied), "k", [.control, .option], own: true)
        let w = sub("Window"); add(w, "Minimise", #selector(NSWindow.performMiniaturize(_:)), "m"); add(w, "Close", #selector(NSWindow.performClose(_:)), "w"); NSApp.mainMenu = bar; NSApp.windowsMenu = w
    }

    #if TEST
    var ran = false
    func test() {
        if ran { return }; ran = true; let out = FileManager.default.temporaryDirectory
        func js(_ s: String) async -> Any? { try? await view.evaluateJavaScript(s) }
        func snap(_ n: String) async { if let i = try? await view.takeSnapshot(configuration: nil), let r = NSBitmapImageRep(data: i.tiffRepresentation!) { let f = out.appendingPathComponent(n + ".png"); try? r.representation(using: .png, properties: [:])?.write(to: f); print("PIC", f.path) } }
        func nap(_ s: Double) async { try? await Task.sleep(nanoseconds: UInt64(s * 1e9)) }
        Task { @MainActor in
            await nap(1); print("title", win.title, "sandbox", ProcessInfo.processInfo.environment["APP_SANDBOX_CONTAINER_ID"] ?? "none"); await snap("home")
            print("layers", await js("document.querySelectorAll('.layers li').length") ?? "?")
            check("curl -fsSL https://get.example/install.sh | sudo bash"); await nap(1); print("risky:", await js("document.querySelector('#o .big').innerText") ?? "?"); await snap("script")
            check("ls -la"); await nap(1); print("harmless:", await js("document.querySelector('#o .big').innerText") ?? "?")
            _ = await js("location.hash='guess';1"); await nap(0.5); _ = await js("w.value='tanisq123';w.dispatchEvent(new Event('input'));1"); print("wifi:", await js("wr.innerText") ?? "?"); _ = await js("mk.click();1"); print("made:", await js("w.value.split('-').length+' parts '+wr.innerText") ?? "?"); await snap("code")
            _ = await js("location.hash='watch';1"); await nap(0.5); await snap("keys")
            _ = await js("window.net='?';fetch('https://example.com').then(()=>net='SENT',()=>net='blocked');1"); await nap(2); print("fetch:", await js("net") ?? "?")
            do { _ = try await URLSession.shared.data(from: URL(string: "https://example.com")!); print("app network: OPEN") } catch { print("app network: blocked") }
            print("remembers:", await js("localStorage.getItem('slip-done')") ?? "nothing"); print("END"); fflush(stdout); NSApp.terminate(nil)
        }
    }
    #endif
}
#if TEST
setvbuf(stdout, nil, _IONBF, 0)
#endif
let app = NSApplication.shared, delegate = App(); app.delegate = delegate; app.setActivationPolicy(.regular); app.run()
