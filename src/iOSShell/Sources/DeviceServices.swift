//
//  DeviceServices.swift - the small ones: Face ID (or Touch ID, or the passcode), the share sheet, a haptic tap
//
//  faceid   { ok: true } once the person is confirmed; "failed" otherwise. Info.plist: NSFaceIDUsageDescription.
//  share    the page's address in the share sheet: { shared: true | false }
//  haptic   a light tap felt in the hand: { }
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import LocalAuthentication
import UIKit

final class DeviceServices {
    func faceID(_ answer: @escaping (NativeResult) -> Void) {
        let context = LAContext()
        var problem: NSError?
        guard context.canEvaluatePolicy(.deviceOwnerAuthentication, error: &problem) else {
            answer(.failure("This device cannot confirm who is holding it."))
            return
        }
        context.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: "Confirm it is you.") { ok, _ in
            DispatchQueue.main.async { answer(ok ? .success(["ok": true]) : .failure("Not confirmed.")) }
        }
    }

    func share(_ address: URL?, from presenter: UIViewController?, source: UIView?, _ answer: @escaping (NativeResult) -> Void) {
        guard let address = address, let presenter = presenter else {
            answer(.failure("Nothing to share."))
            return
        }
        let sheet = UIActivityViewController(activityItems: [address], applicationActivities: nil)
        sheet.popoverPresentationController?.sourceView = source        // an iPad shows the sheet as a popover
        sheet.completionWithItemsHandler = { _, completed, _, _ in answer(.success(["shared": completed])) }
        presenter.present(sheet, animated: true)
    }

    func haptic(_ answer: @escaping (NativeResult) -> Void) {
        UIImpactFeedbackGenerator(style: .medium).impactOccurred()
        answer(.success([:]))
    }
}
