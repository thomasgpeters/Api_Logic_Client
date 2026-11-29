//
//  NativeBridge.swift - the phone's services for the FB app's pages
//
//  The page side is web.js (ImageryNative): a WebNativeButton posts { id, service, args } to the "imagery" message
//  handler; the shell answers by calling ImageryNative.done( id, { ok: true, value: {...} } ) or { ok: false, error }.
//  web.js sends the answer on to the FB app as the button's "captured" (or "failed") event.
//
//  Only the main frame of a page from the app's own server (HTTPS, Shell.json's allowedHosts) is heard, and only for
//  the services Shell.json lists. Each service asks the user once, with the reason in Info.plist (README.md).
//
//  Services:   location   { latitude, longitude, accuracy }            LocationService.swift
//              photo      { jpeg (base64), width, height, type }       PhotoService.swift
//              scan       { text, kind }                               ScanService.swift
//              faceid     { ok }                                       DeviceServices.swift
//              share      { shared }  (the page's address)             DeviceServices.swift
//              haptic     { }                                          DeviceServices.swift
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import WebKit

enum NativeResult {
    case success([String: Any])
    case failure(String)
}

final class NativeBridge: NSObject, WKScriptMessageHandler {
    static let handlerName = "imagery"

    private let config: ShellConfig
    weak var webView: WKWebView?
    private let location = LocationService()
    private let photo = PhotoService()
    private let scan = ScanService()
    private let device = DeviceServices()

    init(config: ShellConfig) {
        self.config = config
        super.init()
    }

    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        let origin = message.frameInfo.securityOrigin
        guard message.frameInfo.isMainFrame, origin.protocol == "https", config.allows(host: origin.host) else { return }
        guard let body = message.body as? [String: Any],
              let id = (body["id"] as? NSNumber)?.intValue,
              let service = body["service"] as? String else { return }
        guard config.allows(service: service) else {
            reply(id, .failure("This app does not use \(service)."))
            return
        }
        let answer: (NativeResult) -> Void = { [weak self] result in self?.reply(id, result) }
        switch service {
        case "location": location.request(answer)
        case "photo":    photo.request(from: presenter(), answer)
        case "scan":     scan.request(from: presenter(), answer)
        case "faceid":   device.faceID(answer)
        case "share":    device.share(webView?.url, from: presenter(), source: webView, answer)
        case "haptic":   device.haptic(answer)
        default:         reply(id, .failure("Unknown service: \(service)"))
        }
    }

    // the answer, back to the page (always on the main thread)
    private func reply(_ id: Int, _ result: NativeResult) {
        var payload: [String: Any]
        switch result {
        case .success(let value): payload = ["ok": true, "value": value]
        case .failure(let reason): payload = ["ok": false, "error": reason]
        }
        guard let data = try? JSONSerialization.data(withJSONObject: payload),
              let json = String(data: data, encoding: .utf8) else { return }
        DispatchQueue.main.async { [weak self] in
            self?.webView?.evaluateJavaScript("window.ImageryNative && window.ImageryNative.done(\(id), \(json));")
        }
    }

    // the view controller a camera or a scanner is shown over
    private func presenter() -> UIViewController? {
        var top = webView?.window?.rootViewController
        while let shown = top?.presentedViewController { top = shown }
        return top
    }
}
