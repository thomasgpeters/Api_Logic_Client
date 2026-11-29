//
//  ShellConfig.swift - what Shell.json says: the app's name, its server, the hosts it may load, the services it may use
//
//      {
//        "name": "Orders",
//        "server": "https://orders.example.com/",          the FB app's address (HTTPS)
//        "allowedHosts": ["orders.example.com"],           pages from these hosts stay in the app; others open in Safari
//        "services": ["location", "photo", "scan", ...],   what the bridge answers (the others are refused)
//        "accentColor": "#0A63C9"
//      }
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import SwiftUI

struct ShellConfig: Decodable {
    let name: String
    let server: URL
    let allowedHosts: [String]
    let services: [String]
    let accentColor: String?

    // Shell.json from the app's bundle; a missing or broken file is a mistake to see at once, while building the app
    static func load() -> ShellConfig {
        guard let url = Bundle.main.url(forResource: "Shell", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let config = try? JSONDecoder().decode(ShellConfig.self, from: data) else {
            fatalError("Shell.json is missing from the app, or is not valid: see src/iOSShell/README.md")
        }
        return config
    }

    func allows(host: String?) -> Bool {
        guard let host = host?.lowercased() else { return false }
        return allowedHosts.contains { $0.lowercased() == host }
    }

    func allows(service: String) -> Bool { services.contains(service) }

    var accent: Color {
        guard let hex = accentColor?.trimmingCharacters(in: CharacterSet(charactersIn: "#")),
              hex.count == 6, let value = UInt32(hex, radix: 16) else { return .accentColor }
        return Color(red: Double((value >> 16) & 0xFF) / 255, green: Double((value >> 8) & 0xFF) / 255, blue: Double(value & 0xFF) / 255)
    }
}
