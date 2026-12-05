import AppKit
import WebKit

let port = 8766
let baseURL = URL(string: "http://127.0.0.1:\(port)/")!
let searchPath = "/opt/homebrew/bin:/opt/homebrew/opt/openjdk@21/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
let settings = UserDefaults.standard
let environment = ProcessInfo.processInfo.environment

/// Vị trí apiscan.py, theo thứ tự ưu tiên: biến môi trường APISCAN_HOME (thư mục repo), khoá `projectDir` trong
/// `defaults write vn.datn.apiscan projectDir <repo>`, bản script đóng gói trong app khi build, rồi repo chứa app.
let scriptCandidates: [String] = {
    var c: [String] = []
    for root in [environment["APISCAN_HOME"], settings.string(forKey: "projectDir")].compactMap({ $0 }) {
        c.append(root + "/04_code/scripts/apiscan.py")
    }
    if let res = Bundle.main.resourcePath { c.append(res + "/apiscan/apiscan.py") }
    var dir = Bundle.main.bundleURL.deletingLastPathComponent()
    for _ in 0..<6 {
        c.append(dir.appendingPathComponent("04_code/scripts/apiscan.py").path)
        c.append(dir.appendingPathComponent("scripts/apiscan.py").path)
        dir = dir.deletingLastPathComponent()
    }
    return c
}()
let scriptPath = scriptCandidates.first { FileManager.default.fileExists(atPath: $0) }
let dataDir = environment["APISCAN_DATA_DIR"] ?? settings.string(forKey: "dataDir") ?? (NSHomeDirectory() + "/apiscan-ui")

final class AppDelegate: NSObject, NSApplicationDelegate, NSWindowDelegate {
    var server: Process?
    var windows: [BrowserWindow] = []
    var splash: NSWindow?

    func applicationDidFinishLaunching(_ note: Notification) {
        buildMenu()
        guard let script = scriptPath else {
            fail("Không tìm thấy apiscan.py.",
                 "Build lại app bằng 04_code/macos-app/build.sh, hoặc chỉ tới repo:\n"
                 + "defaults write vn.datn.apiscan projectDir <thư mục repo>")
            return
        }
        NSLog("APIScan dùng %@, dữ liệu ở %@", script, dataDir)
        showSplash()
        if serverAlive() {
            openMain()
        } else if portBusy() {
            fail("Cổng \(port) đang bị chương trình khác dùng.", "Đóng chương trình đó rồi mở lại APIScan.")
        } else {
            startServer()
        }
    }

    func serverAlive() -> Bool {
        var req = URLRequest(url: baseURL.appendingPathComponent("api/config"))
        req.timeoutInterval = 0.8
        let sem = DispatchSemaphore(value: 0)
        var ok = false
        URLSession.shared.dataTask(with: req) { _, resp, _ in
            ok = (resp as? HTTPURLResponse)?.statusCode == 200
            sem.signal()
        }.resume()
        _ = sem.wait(timeout: .now() + 1.2)
        return ok
    }

    func portBusy() -> Bool {
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/sbin/lsof")
        p.arguments = ["-nP", "-iTCP:\(port)", "-sTCP:LISTEN"]
        p.standardOutput = FileHandle.nullDevice
        p.standardError = FileHandle.nullDevice
        try? p.run()
        p.waitUntilExit()
        return p.terminationStatus == 0
    }

    func startServer() {
        guard let scriptPath else { return }
        try? FileManager.default.createDirectory(atPath: dataDir, withIntermediateDirectories: true)
        let logPath = dataDir + "/server.log"
        FileManager.default.createFile(atPath: logPath, contents: nil)
        let log = FileHandle(forWritingAtPath: logPath)
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/bin/env")
        p.arguments = ["python3", scriptPath, "ui", "--port", String(port), "--data-dir", dataDir, "--no-browser"]
        p.currentDirectoryURL = URL(fileURLWithPath: NSHomeDirectory())
        var env = ProcessInfo.processInfo.environment
        env["PATH"] = searchPath
        env["PYTHONUNBUFFERED"] = "1"
        p.environment = env
        p.standardOutput = log
        p.standardError = log
        p.terminationHandler = { [weak self] proc in
            DispatchQueue.main.async {
                guard let self, self.server === proc, !self.quitting else { return }
                self.server = nil
                self.fail("Máy chủ giao diện đã dừng bất ngờ.", "Xem nhật ký: \(logPath)")
            }
        }
        do { try p.run() } catch {
            fail("Không chạy được Python.", "Cần python3 (Homebrew hoặc Xcode Command Line Tools).\n\(error.localizedDescription)")
            return
        }
        server = p
        waitForServer(tries: 60, logPath: logPath)
    }

    func waitForServer(tries: Int, logPath: String) {
        DispatchQueue.global().async {
            let alive = self.serverAlive()
            DispatchQueue.main.async {
                if alive { self.openMain() }
                else if tries <= 0 { self.fail("Máy chủ giao diện không khởi động được.", "Xem nhật ký: \(logPath)") }
                else { DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { self.waitForServer(tries: tries - 1, logPath: logPath) } }
            }
        }
    }

    func showSplash() {
        let w = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 360, height: 150), styleMask: [.titled], backing: .buffered, defer: false)
        w.titlebarAppearsTransparent = true
        w.isMovableByWindowBackground = true
        let stack = NSStackView()
        stack.orientation = .vertical
        stack.spacing = 12
        let icon = NSImageView(image: NSApp.applicationIconImage)
        icon.widthAnchor.constraint(equalToConstant: 56).isActive = true
        icon.heightAnchor.constraint(equalToConstant: 56).isActive = true
        let label = NSTextField(labelWithString: "Đang khởi động APIScan…")
        label.font = .systemFont(ofSize: 13, weight: .medium)
        let spin = NSProgressIndicator()
        spin.style = .spinning
        spin.controlSize = .small
        spin.startAnimation(nil)
        [icon, label, spin].forEach(stack.addArrangedSubview)
        stack.translatesAutoresizingMaskIntoConstraints = false
        w.contentView?.addSubview(stack)
        if let v = w.contentView {
            stack.centerXAnchor.constraint(equalTo: v.centerXAnchor).isActive = true
            stack.centerYAnchor.constraint(equalTo: v.centerYAnchor, constant: -8).isActive = true
        }
        w.center()
        w.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
        splash = w
    }

    func openMain() {
        splash?.orderOut(nil)
        splash = nil
        let w = BrowserWindow(url: baseURL, app: self, main: true)
        windows.append(w)
        w.window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
    }

    func openSecondary(_ config: WKWebViewConfiguration) -> WKWebView {
        let w = BrowserWindow(url: nil, app: self, main: false, config: config)
        windows.append(w)
        w.window.makeKeyAndOrderFront(nil)
        return w.web
    }

    func closed(_ w: BrowserWindow) {
        windows.removeAll { $0 === w }
    }

    func fail(_ title: String, _ detail: String) {
        splash?.orderOut(nil)
        let a = NSAlert()
        a.messageText = title
        a.informativeText = detail
        a.alertStyle = .warning
        a.addButton(withTitle: "Thoát")
        a.runModal()
        quitting = true
        NSApp.terminate(nil)
    }

    var quitting = false

    func runningJobs() -> Int {
        guard server != nil else { return 0 }
        var req = URLRequest(url: baseURL.appendingPathComponent("api/jobs"))
        req.timeoutInterval = 1
        let sem = DispatchSemaphore(value: 0)
        var n = 0
        URLSession.shared.dataTask(with: req) { data, _, _ in
            if let data, let arr = try? JSONSerialization.jsonObject(with: data) as? [[String: Any]] {
                n = arr.filter { ($0["status"] as? String) == "running" }.count
            }
            sem.signal()
        }.resume()
        _ = sem.wait(timeout: .now() + 1.5)
        return n
    }

    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        if !quitting, runningJobs() > 0 {
            let a = NSAlert()
            a.messageText = "Đang có lần quét chưa xong."
            a.informativeText = "Thoát APIScan sẽ dừng máy chủ giao diện và lần quét đang chạy."
            a.addButton(withTitle: "Thoát")
            a.addButton(withTitle: "Huỷ")
            if a.runModal() != .alertFirstButtonReturn { return .terminateCancel }
        }
        quitting = true
        return .terminateNow
    }

    func applicationWillTerminate(_ note: Notification) {
        if let s = server, s.isRunning {
            s.terminate()
            s.waitUntilExit()
        }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

    @objc func newMainWindow(_ sender: Any?) {
        if serverAlive() { openMain() }
    }

    @objc func openInBrowser(_ sender: Any?) {
        let url = (NSApp.keyWindow?.delegate as? BrowserWindow)?.web.url ?? baseURL
        NSWorkspace.shared.open(url)
    }

    @objc func openLog(_ sender: Any?) {
        NSWorkspace.shared.open(URL(fileURLWithPath: dataDir + "/server.log"))
    }

    @objc func openDataFolder(_ sender: Any?) {
        NSWorkspace.shared.open(URL(fileURLWithPath: dataDir))
    }

    func buildMenu() {
        let main = NSMenu()
        func item(_ title: String, _ sel: Selector?, _ key: String = "", _ mods: NSEvent.ModifierFlags = .command, target: AnyObject? = nil) -> NSMenuItem {
            let i = NSMenuItem(title: title, action: sel, keyEquivalent: key)
            i.keyEquivalentModifierMask = mods
            i.target = target
            return i
        }
        let appMenu = NSMenu()
        appMenu.addItem(item("Giới thiệu APIScan", #selector(NSApplication.orderFrontStandardAboutPanel(_:))))
        appMenu.addItem(.separator())
        appMenu.addItem(item("Ẩn APIScan", #selector(NSApplication.hide(_:)), "h"))
        appMenu.addItem(item("Ẩn ứng dụng khác", #selector(NSApplication.hideOtherApplications(_:)), "h", [.command, .option]))
        appMenu.addItem(item("Hiện tất cả", #selector(NSApplication.unhideAllApplications(_:))))
        appMenu.addItem(.separator())
        appMenu.addItem(item("Thoát APIScan", #selector(NSApplication.terminate(_:)), "q"))

        let file = NSMenu(title: "Tệp")
        file.addItem(item("Cửa sổ mới", #selector(newMainWindow(_:)), "n", target: self))
        file.addItem(item("Đóng cửa sổ", #selector(NSWindow.performClose(_:)), "w"))
        file.addItem(.separator())
        file.addItem(item("In hoặc xuất PDF…", #selector(BrowserWindow.printPage(_:)), "p"))
        file.addItem(.separator())
        file.addItem(item("Mở thư mục dữ liệu", #selector(openDataFolder(_:)), target: self))
        file.addItem(item("Mở nhật ký máy chủ", #selector(openLog(_:)), target: self))

        let edit = NSMenu(title: "Sửa")
        edit.addItem(item("Hoàn tác", Selector(("undo:")), "z"))
        edit.addItem(item("Làm lại", Selector(("redo:")), "z", [.command, .shift]))
        edit.addItem(.separator())
        edit.addItem(item("Cắt", #selector(NSText.cut(_:)), "x"))
        edit.addItem(item("Chép", #selector(NSText.copy(_:)), "c"))
        edit.addItem(item("Dán", #selector(NSText.paste(_:)), "v"))
        edit.addItem(item("Chọn tất cả", #selector(NSText.selectAll(_:)), "a"))
        edit.addItem(.separator())
        edit.addItem(item("Tìm…", #selector(BrowserWindow.findInPage(_:)), "f"))

        let view = NSMenu(title: "Xem")
        view.addItem(item("Tải lại", #selector(BrowserWindow.reload(_:)), "r"))
        view.addItem(item("Quay lại", #selector(BrowserWindow.goBack(_:)), "["))
        view.addItem(item("Tiếp", #selector(BrowserWindow.goForward(_:)), "]"))
        view.addItem(.separator())
        view.addItem(item("Phóng to chữ", #selector(BrowserWindow.zoomIn(_:)), "+"))
        view.addItem(item("Thu nhỏ chữ", #selector(BrowserWindow.zoomOut(_:)), "-"))
        view.addItem(item("Cỡ thật", #selector(BrowserWindow.zoomReset(_:)), "0"))
        view.addItem(.separator())
        view.addItem(item("Mở trong trình duyệt", #selector(openInBrowser(_:)), target: self))
        view.addItem(item("Toàn màn hình", #selector(NSWindow.toggleFullScreen(_:)), "f", [.command, .control]))

        let win = NSMenu(title: "Cửa sổ")
        win.addItem(item("Thu nhỏ", #selector(NSWindow.performMiniaturize(_:)), "m"))
        win.addItem(item("Phóng to", #selector(NSWindow.performZoom(_:))))
        win.addItem(.separator())
        win.addItem(item("Đưa tất cả ra trước", #selector(NSApplication.arrangeInFront(_:))))
        NSApp.windowsMenu = win

        for (title, m) in [("APIScan", appMenu), ("Tệp", file), ("Sửa", edit), ("Xem", view), ("Cửa sổ", win)] {
            let top = NSMenuItem(title: title, action: nil, keyEquivalent: "")
            top.submenu = m
            main.addItem(top)
        }
        NSApp.mainMenu = main
    }
}

final class WeakHandler: NSObject, WKScriptMessageHandler {
    weak var target: BrowserWindow?
    init(_ t: BrowserWindow) { target = t }
    func userContentController(_ c: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any], (body["action"] as? String) == "print" else { return }
        target?.printPage(nil)
    }
}

final class BrowserWindow: NSObject, NSWindowDelegate, WKNavigationDelegate, WKUIDelegate, WKDownloadDelegate {
    let window: NSWindow
    let web: WKWebView
    weak var app: AppDelegate?

    init(url: URL?, app: AppDelegate, main: Bool, config: WKWebViewConfiguration? = nil) {
        self.app = app
        let cfg = config ?? WKWebViewConfiguration()
        let fresh = config == nil
        cfg.preferences.isElementFullscreenEnabled = true
        web = WKWebView(frame: .zero, configuration: cfg)
        web.allowsBackForwardNavigationGestures = true
        web.allowsMagnification = true
        web.setValue(false, forKey: "drawsBackground")
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: main ? 1360 : 1100, height: main ? 880 : 800),
                          styleMask: [.titled, .closable, .miniaturizable, .resizable],
                          backing: .buffered, defer: false)
        super.init()
        if fresh { cfg.userContentController.add(WeakHandler(self), name: "apiscan") }
        window.title = "APIScan"
        window.minSize = NSSize(width: 720, height: 480)
        window.contentView = web
        window.delegate = self
        window.tabbingMode = .preferred
        window.isReleasedWhenClosed = false
        if main {
            window.setFrameAutosaveName("APIScanMain")
            if !window.setFrameUsingName("APIScanMain") { window.center() }
        } else {
            window.cascadeTopLeft(from: NSPoint(x: 80, y: 80))
        }
        web.navigationDelegate = self
        web.uiDelegate = self
        web.addObserver(self, forKeyPath: "title", options: .new, context: nil)
        if let url { web.load(URLRequest(url: url)) }
    }

    override func observeValue(forKeyPath keyPath: String?, of object: Any?, change: [NSKeyValueChangeKey: Any]?, context: UnsafeMutableRawPointer?) {
        let t = web.title ?? ""
        window.title = t.isEmpty || t == "apiscan" ? "APIScan" : t
    }

    func windowWillClose(_ notification: Notification) {
        web.removeObserver(self, forKeyPath: "title")
        app?.closed(self)
    }

    static func isLocal(_ url: URL?) -> Bool {
        guard let url else { return false }
        if url.scheme == "about" || url.scheme == "blob" || url.scheme == "data" { return true }
        return (url.host == "127.0.0.1" || url.host == "localhost") && url.port == port
    }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        if action.shouldPerformDownload { decisionHandler(.download); return }
        if !BrowserWindow.isLocal(action.request.url) {
            if let u = action.request.url { NSWorkspace.shared.open(u) }
            decisionHandler(.cancel)
            return
        }
        decisionHandler(.allow)
    }

    func webView(_ webView: WKWebView, decidePolicyFor response: WKNavigationResponse, decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void) {
        if let http = response.response as? HTTPURLResponse,
           let cd = http.value(forHTTPHeaderField: "Content-Disposition"), cd.lowercased().contains("attachment") {
            decisionHandler(.download)
            return
        }
        decisionHandler(response.canShowMIMEType ? .allow : .download)
    }

    func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) { download.delegate = self }
    func webView(_ webView: WKWebView, navigationResponse: WKNavigationResponse, didBecome download: WKDownload) { download.delegate = self }

    func download(_ download: WKDownload, decideDestinationUsing response: URLResponse, suggestedFilename: String, completionHandler: @escaping (URL?) -> Void) {
        let panel = NSSavePanel()
        panel.nameFieldStringValue = suggestedFilename
        panel.directoryURL = FileManager.default.urls(for: .downloadsDirectory, in: .userDomainMask).first
        panel.beginSheetModal(for: window) { r in
            guard r == .OK, let url = panel.url else { completionHandler(nil); return }
            try? FileManager.default.removeItem(at: url)
            completionHandler(url)
        }
    }

    func download(_ download: WKDownload, didFailWithError error: Error, resumeData: Data?) {
        let a = NSAlert(error: error)
        a.beginSheetModal(for: window)
    }

    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        guard BrowserWindow.isLocal(action.request.url) else {
            if let u = action.request.url { NSWorkspace.shared.open(u) }
            return nil
        }
        return app?.openSecondary(configuration)
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let a = NSAlert()
        a.messageText = message
        a.addButton(withTitle: "OK")
        a.beginSheetModal(for: window) { _ in completionHandler() }
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let a = NSAlert()
        a.messageText = message
        a.addButton(withTitle: "OK")
        a.addButton(withTitle: "Huỷ")
        a.beginSheetModal(for: window) { r in completionHandler(r == .alertFirstButtonReturn) }
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
        let a = NSAlert()
        a.messageText = prompt
        let f = NSTextField(frame: NSRect(x: 0, y: 0, width: 280, height: 24))
        f.stringValue = defaultText ?? ""
        a.accessoryView = f
        a.addButton(withTitle: "OK")
        a.addButton(withTitle: "Huỷ")
        a.beginSheetModal(for: window) { r in completionHandler(r == .alertFirstButtonReturn ? f.stringValue : nil) }
    }

    func webView(_ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        let p = NSOpenPanel()
        p.allowsMultipleSelection = parameters.allowsMultipleSelection
        p.canChooseDirectories = parameters.allowsDirectories
        p.canChooseFiles = true
        p.beginSheetModal(for: window) { r in completionHandler(r == .OK ? p.urls : nil) }
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) { showError(error) }
    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) { showError(error) }

    func showError(_ error: Error) {
        let ns = error as NSError
        if ns.code == NSURLErrorCancelled || ns.domain == "WebKitErrorDomain" { return }
        let a = NSAlert()
        a.messageText = "Không tải được trang."
        a.informativeText = "\(error.localizedDescription)\nMáy chủ giao diện có thể đã dừng. Thoát và mở lại APIScan."
        a.beginSheetModal(for: window)
    }

    @objc func printPage(_ sender: Any?) {
        let info = NSPrintInfo.shared.copy() as! NSPrintInfo
        info.topMargin = 36; info.bottomMargin = 36; info.leftMargin = 36; info.rightMargin = 36
        info.horizontalPagination = .fit
        info.verticalPagination = .automatic
        info.isVerticallyCentered = false
        let op = web.printOperation(with: info)
        op.showsPrintPanel = true
        op.showsProgressPanel = true
        op.view?.frame = web.bounds
        op.runModal(for: window, delegate: nil, didRun: nil, contextInfo: nil)
    }

    @objc func reload(_ sender: Any?) { web.reload() }
    @objc func goBack(_ sender: Any?) { web.goBack() }
    @objc func goForward(_ sender: Any?) { web.goForward() }
    @objc func zoomIn(_ sender: Any?) { web.pageZoom = min(web.pageZoom + 0.1, 2.5) }
    @objc func zoomOut(_ sender: Any?) { web.pageZoom = max(web.pageZoom - 0.1, 0.5) }
    @objc func zoomReset(_ sender: Any?) { web.pageZoom = 1 }
    @objc func findInPage(_ sender: Any?) {
        let a = NSAlert()
        a.messageText = "Tìm trong trang"
        let f = NSTextField(frame: NSRect(x: 0, y: 0, width: 280, height: 24))
        a.accessoryView = f
        a.addButton(withTitle: "Tìm")
        a.addButton(withTitle: "Huỷ")
        a.window.initialFirstResponder = f
        a.beginSheetModal(for: window) { [weak self] r in
            guard r == .alertFirstButtonReturn, !f.stringValue.isEmpty, let self else { return }
            let cfg = WKFindConfiguration()
            cfg.wraps = true
            self.web.find(f.stringValue, configuration: cfg) { _ in }
        }
    }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()
