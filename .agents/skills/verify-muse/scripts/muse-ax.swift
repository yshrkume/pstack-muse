// Accessibility reader and presser for the Muse Mac app (com.meta.endo).
// muse-ui compiles and runs this; see muse-ui for the commands.
import ApplicationServices
import AppKit
import Foundation

func fail(_ message: String) -> Never {
    FileHandle.standardError.write((message + "\n").data(using: .utf8)!)
    exit(1)
}

func attr(_ e: AXUIElement, _ name: String) -> AnyObject? {
    var value: AnyObject?
    return AXUIElementCopyAttributeValue(e, name as CFString, &value) == .success ? value : nil
}

func str(_ e: AXUIElement, _ name: String) -> String {
    guard let v = attr(e, name) else { return "" }
    if let s = v as? String { return s }
    if let n = v as? NSNumber { return n.stringValue }
    return ""
}

func children(_ e: AXUIElement) -> [AXUIElement] {
    (attr(e, kAXChildrenAttribute) as? [AXUIElement]) ?? []
}

func frame(_ e: AXUIElement) -> CGRect {
    var origin = CGPoint.zero, size = CGSize.zero
    if let p = attr(e, kAXPositionAttribute) { AXValueGetValue(p as! AXValue, .cgPoint, &origin) }
    if let s = attr(e, kAXSizeAttribute) { AXValueGetValue(s as! AXValue, .cgSize, &size) }
    return CGRect(origin: origin, size: size)
}

func name(_ e: AXUIElement) -> String {
    let t = str(e, kAXTitleAttribute)
    return t.isEmpty ? str(e, kAXDescriptionAttribute) : t
}

func walk(_ e: AXUIElement, _ depth: Int = 0, _ visit: (AXUIElement, Int) -> Bool) {
    if !visit(e, depth) { return }
    for c in children(e) { walk(c, depth + 1, visit) }
}

func first(_ root: AXUIElement, _ pred: (AXUIElement) -> Bool) -> AXUIElement? {
    var found: AXUIElement?
    walk(root) { e, _ in
        if found != nil { return false }
        if pred(e) { found = e; return false }
        return true
    }
    return found
}

func all(_ root: AXUIElement, _ pred: (AXUIElement) -> Bool) -> [AXUIElement] {
    var out: [AXUIElement] = []
    walk(root) { e, _ in
        if pred(e) { out.append(e) }
        return true
    }
    return out
}

guard AXIsProcessTrusted() else {
    fail("this terminal app lacks Accessibility permission (System Settings > Privacy & Security > Accessibility)")
}
guard let app = NSRunningApplication.runningApplications(withBundleIdentifier: "com.meta.endo").first else {
    fail("Muse is not running")
}
let appEl = AXUIElementCreateApplication(app.processIdentifier)
AXUIElementSetMessagingTimeout(appEl, 5)
let windows = (attr(appEl, kAXWindowsAttribute) as? [AXUIElement]) ?? []
guard let win = windows.first(where: { str($0, kAXIdentifierAttribute) == "hatch-full" || str($0, kAXTitleAttribute) == "Muse" }) else {
    fail("Muse has no main window (click its Dock icon)")
}

func sideNav() -> AXUIElement {
    guard let nav = first(win, { str($0, kAXSubroleAttribute) == "AXLandmarkNavigation" && name($0) == "Side chats" }) else {
        fail("the side chat list is not visible (widen the Muse window or pin the side chats panel)")
    }
    return nav
}

let fixedButtons: Set<String> = ["Main chat", "Channels", "Side chats", "New side chat"]

// A side chat button's name is its title plus state the app appends, such as
// " Unread updates", an age like " 22m", or " More thread actions" while hovered.
func chatTitle(_ e: AXUIElement) -> String {
    name(e).replacingOccurrences(of: #"( Unread updates)?( [0-9]+[smhdw])?( More thread actions)?$"#, with: "", options: .regularExpression)
}

func chatButtons() -> [AXUIElement] {
    all(sideNav(), { str($0, kAXRoleAttribute) == "AXButton" }).filter {
        let t = chatTitle($0)
        return !t.isEmpty && !fixedButtons.contains(t) && !t.hasPrefix("Main chat") && !t.contains(" Channel conversation")
    }
}

func messageLog() -> AXUIElement? {
    first(win, { str($0, kAXSubroleAttribute) == "AXApplicationLog" && name($0) == "Chat messages" })
}

func composer() -> AXUIElement? {
    first(win, { str($0, kAXRoleAttribute) == "AXTextArea" && name($0).hasPrefix("Message") })
}

func button(_ title: String) -> AXUIElement? {
    first(win, { str($0, kAXRoleAttribute) == "AXButton" && name($0) == title })
}

// The connection text and the assistant name exist only while the right panel is open.
// The button that opens it is named after the assistant, which differs per user, and is
// the first button after the composer's "Attach file". Skip a "Stop task: <task>" button,
// which sits next to it while Muse works in a browser.
func panelButton() -> AXUIElement? {
    var seenAttach = false
    var found: AXUIElement?
    walk(win) { e, _ in
        if found != nil { return false }
        guard str(e, kAXRoleAttribute) == "AXButton" else { return true }
        let n = name(e)
        if n == "Attach file" { seenAttach = true } else if seenAttach && !n.isEmpty && !n.hasPrefix("Stop task") { found = e }
        return true
    }
    return found
}

func openPanel() {
    if button("Close panel") != nil { return }
    guard let b = panelButton() else { fail("no button to open the right panel") }
    press(b)
    for _ in 0..<20 where button("Close panel") == nil { usleep(250_000) }
    if button("Close panel") == nil { fail("the right panel did not open") }
}

// Click at a point: for controls whose accessible press does nothing or the wrong thing.
func click(_ p: CGPoint) {
    app.activate()
    usleep(400_000)
    for type in [CGEventType.leftMouseDown, .leftMouseUp] {
        CGEvent(mouseEventSource: nil, mouseType: type, mouseCursorPosition: p, mouseButton: .left)?.post(tap: .cghidEventTap)
        usleep(80_000)
    }
}

func press(_ e: AXUIElement, _ action: String = kAXPressAction) {
    app.activate()
    let r = AXUIElementPerformAction(e, action as CFString)
    if r != .success { fail("\(action) failed: \(r.rawValue)") }
}

func rect(_ r: CGRect) -> String { "\(Int(r.minX)),\(Int(r.minY)),\(Int(r.width)),\(Int(r.height))" }

let args = Array(CommandLine.arguments.dropFirst())
switch args.first ?? "" {
case "status":
    // The right panel shows the assistant's name and its state right after the avatar.
    // The state is a connection word, or what Muse is doing, such as "Updating login".
    let parts = all(win, { ["AXImage", "AXStaticText"].contains(str($0, kAXRoleAttribute)) })
    if button("Close panel") == nil {
        print("connection=(right panel closed)")
    } else if let i = parts.firstIndex(where: { name($0) == "Muse avatar" }), i + 2 < parts.count {
        print("connection=\(str(parts[i + 2], kAXValueAttribute))")
        print("assistant=\(str(parts[i + 1], kAXValueAttribute))")
    } else {
        print("connection=(no status text)")
    }
    print("sidechats=\(chatButtons().count)")
    print("chat_open=\(messageLog() != nil)")
case "chats":
    for b in chatButtons() { print(chatTitle(b)) }
case "current":
    // The side chat list marks the open chat with aria-current=page. A new side chat
    // has no row until its first turn, but a composer is already showing.
    if let row = all(sideNav(), { str($0, kAXRoleAttribute) == "AXButton" }).first(where: { str($0, "AXARIACurrent") == "page" }) {
        let t = chatTitle(row)
        print(t.hasPrefix("Main chat") ? "Main chat" : t == "New side chat" ? "(new side chat)" : t)
    } else {
        print(composer() == nil ? "(no chat open)" : "(new side chat)")
    }
case "focus":
    guard let c = composer() else { fail("no composer: open a chat first") }
    let f = frame(c)
    click(CGPoint(x: f.midX, y: f.midY))
    print("focused composer")
case "new":
    guard let b = first(sideNav(), { str($0, kAXRoleAttribute) == "AXButton" && name($0) == "New side chat" }) else { fail("no New side chat button") }
    press(b)
    print("pressed New side chat")
case "panel":
    openPanel()
    print("right panel open")
case "open", "menu":
    guard args.count > 1 else { fail("usage: \(args[0]) <title>") }
    if args == ["open", "Main chat"] {
        guard let main = first(sideNav(), { str($0, kAXRoleAttribute) == "AXButton" && name($0).hasPrefix("Main chat") }) else { fail("no Main chat button") }
        press(main)
        print("open Main chat")
        exit(0)
    }
    guard let b = chatButtons().first(where: { chatTitle($0) == args[1] }) else { fail("no side chat titled: \(args[1])") }
    if args[0] == "open" {
        // A side chat row ignores the accessible press, so click its left part, away from
        // the "More thread actions" button that appears on its right.
        let f = frame(b)
        click(CGPoint(x: f.minX + f.width * 0.3, y: f.midY))
    } else {
        press(b, kAXShowMenuAction)
    }
    print("\(args[0]) \(args[1])")
case "press":
    // Press a button or menu item anywhere in Muse by its exact name.
    guard args.count > 1 else { fail("usage: press <name>") }
    let scopes = [win] + windows.filter { $0 != win } + [appEl]
    for s in scopes {
        if let b = first(s, { ["AXButton", "AXMenuItem", "AXCheckBox"].contains(str($0, kAXRoleAttribute)) && name($0) == args[1] }) {
            press(b)
            print("pressed \(args[1])")
            exit(0)
        }
    }
    fail("nothing named \(args[1]) to press")
case "messages":
    guard let log = messageLog() else { fail("no chat is open") }
    for t in all(log, { str($0, kAXRoleAttribute) == "AXStaticText" }) {
        let v = str(t, kAXValueAttribute)
        if !v.isEmpty { print(v) }
    }
case "composer":
    // The text waiting in the composer, empty when nothing is typed.
    guard let c = composer() else { fail("no composer: open a chat first") }
    print(str(c, kAXValueAttribute))
case "buttons":
    // Every button name in the window, to find a new handle after a Muse update.
    for b in all(win, { ["AXButton", "AXMenuItem", "AXPopUpButton"].contains(str($0, kAXRoleAttribute)) }) {
        let n = name(b)
        if !n.isEmpty { print(n) }
    }
case "frames":
    // window=<x,y,w,h> and log=<x,y,w,h> for screenshots and the composer click.
    print("window=\(rect(frame(win)))")
    if let c = composer() { print("composer=\(rect(frame(c)))") }
    if let log = messageLog() { print("log=\(rect(frame(log)))") }
case "tree":
    let limit = args.count > 1 ? Int(args[1]) ?? 30 : 30
    walk(win) { e, d in
        if d > limit { return false }
        let parts = [str(e, kAXRoleAttribute), str(e, kAXSubroleAttribute), name(e), String(str(e, kAXValueAttribute).prefix(60)), str(e, kAXPlaceholderValueAttribute)]
        print(String(repeating: " ", count: min(d, 40)) + parts.filter { !$0.isEmpty }.joined(separator: " | "))
        return true
    }
default:
    fail("usage: muse-ax status|chats|current|composer|focus|new|panel|open <t>|menu <t>|press <name>|messages|buttons|frames|tree [depth]")
}
