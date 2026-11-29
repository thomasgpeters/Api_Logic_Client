//
//  ShellView.swift - the screen: the FB app's pages in a WKWebView, and a page of its own when the server is out of reach
//
//  - Pages from Shell.json's allowedHosts stay in the app; any other link opens in Safari (or the app it belongs to).
//  - Pull down to reload. When the server cannot be reached, the shell says so, with Retry.
//  - The bridge (NativeBridge) is attached as the "imagery" message handler; web.js finds it there.
//  - One app for the iPhone and the iPad; both get the mobile pages (preferredContentMode .mobile).
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import SwiftUI
import WebKit

final class ShellModel: NSObject, ObservableObject, WKNavigationDelegate {
    let config: ShellConfig
    let webView: WKWebView
    private let bridge: NativeBridge
    @Published var unreachable: String? = nil      // why the server could not be reached; nil while all is well

    init(config: ShellConfig) {
        self.config = config
        let contentController = WKUserContentController()
        let configuration = WKWebViewConfiguration()
        configuration.userContentController = contentController
        configuration.allowsInlineMediaPlayback = true
        configuration.websiteDataStore = .default()       // the session cookie survives a restart of the app
        // one wrapper for the iPhone and the iPad: both get the mobile pages. An iPad's web view would otherwise ask
        // for the desktop site, as Safari on an iPad does (there, desktop mode is the person's own switch)
        configuration.defaultWebpagePreferences.preferredContentMode = .mobile
        webView = WKWebView(frame: .zero, configuration: configuration)
        bridge = NativeBridge(config: config)
        super.init()
        bridge.webView = webView
        contentController.add(bridge, name: NativeBridge.handlerName)
        webView.navigationDelegate = self
        webView.allowsBackForwardNavigationGestures = true
        webView.scrollView.contentInsetAdjustmentBehavior = .never   // web.css keeps clear of the notch and home bar
        let refresh = UIRefreshControl()
        refresh.addTarget(self, action: #selector(pulledToRefresh(_:)), for: .valueChanged)
        webView.scrollView.refreshControl = refresh
        load()
    }

    func load() {
        unreachable = nil
        webView.load(URLRequest(url: config.server))
    }

    @objc private func pulledToRefresh(_ control: UIRefreshControl) {
        if webView.url == nil { load() } else { webView.reload() }
        control.endRefreshing()
    }

    // only the app's own server inside the app; everything else in Safari
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { decisionHandler(.cancel); return }
        if url.scheme == "about" || (url.scheme == "https" && config.allows(host: url.host)) {
            decisionHandler(.allow)
            return
        }
        decisionHandler(.cancel)
        if action.targetFrame?.isMainFrame ?? true { UIApplication.shared.open(url) }   // a link the person tapped; not an embedded frame's
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        cannotReach(error)
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        cannotReach(error)
    }

    private func cannotReach(_ error: Error) {
        if (error as NSError).code == NSURLErrorCancelled { return }   // a link sent to Safari, not a failure
        unreachable = error.localizedDescription
    }
}

struct WebViewHost: UIViewRepresentable {
    let webView: WKWebView
    func makeUIView(context: Context) -> WKWebView { webView }
    func updateUIView(_ uiView: WKWebView, context: Context) {}
}

struct ShellView: View {
    @StateObject private var model: ShellModel

    init(config: ShellConfig) {
        _model = StateObject(wrappedValue: ShellModel(config: config))
    }

    var body: some View {
        ZStack {
            WebViewHost(webView: model.webView)
                .ignoresSafeArea()            // under the notch and home bar: web.css keeps the page's content clear of them
            if let reason = model.unreachable {
                VStack(spacing: 16) {
                    Image(systemName: "wifi.exclamationmark").font(.system(size: 44)).foregroundStyle(.secondary)
                    Text("\(model.config.name) cannot reach its server").font(.title3.weight(.semibold))
                    Text(reason).font(.callout).foregroundStyle(.secondary).multilineTextAlignment(.center)
                    Button("Retry") { model.load() }.buttonStyle(.borderedProminent)
                }
                .padding(32)
                .frame(maxWidth: .infinity, maxHeight: .infinity)
                .background(Color(.systemBackground))
            }
        }
    }
}
