//
//  ShellApp.swift - Imagery Shell: a FutureBasic Web Toolkit app on the iPhone and iPad
//
//  The app is one screen: the FB app's pages (ShellView), loaded from the server Shell.json names. The phone's
//  services reach those pages through the bridge (NativeBridge.swift). Nothing in this folder is app-specific:
//  an app is this template with its own Shell.json and icon. Design: docs/design/iOS Design.md.
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import SwiftUI

@main
struct ShellApp: App {
    private let config = ShellConfig.load()

    var body: some Scene {
        WindowGroup {
            ShellView(config: config)
                .tint(config.accent)
        }
    }
}
