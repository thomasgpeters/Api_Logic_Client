//
//  ScanService.swift - a barcode or QR code: { text, kind }
//
//  Apple's live scanner (VisionKit, iOS 16 and later, on devices with the Neural Engine). The first code the camera
//  recognises is the answer; Cancel answers "failed". Info.plist: NSCameraUsageDescription.
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import UIKit
import VisionKit

final class ScanService: NSObject, DataScannerViewControllerDelegate {
    private var answer: ((NativeResult) -> Void)?
    private weak var shown: UIViewController?

    func request(from presenter: UIViewController?, _ answer: @escaping (NativeResult) -> Void) {
        guard DataScannerViewController.isSupported, DataScannerViewController.isAvailable else {
            answer(.failure("This device cannot scan codes, or the camera was not allowed."))
            return
        }
        guard let presenter = presenter, self.answer == nil else {
            answer(.failure("The camera is busy."))
            return
        }
        self.answer = answer
        let scanner = DataScannerViewController(recognizedDataTypes: [.barcode()], qualityLevel: .balanced,
                                                recognizesMultipleItems: false, isHighlightingEnabled: true)
        scanner.delegate = self
        scanner.navigationItem.leftBarButtonItem = UIBarButtonItem(systemItem: .cancel, primaryAction: UIAction { [weak self] _ in
            self?.finish(.failure("No code was scanned."))
        })
        let navigation = UINavigationController(rootViewController: scanner)
        shown = navigation
        presenter.present(navigation, animated: true) {
            try? scanner.startScanning()
        }
    }

    func dataScanner(_ dataScanner: DataScannerViewController, didAdd addedItems: [RecognizedItem], allItems: [RecognizedItem]) {
        for item in addedItems {
            if case .barcode(let code) = item, let text = code.payloadStringValue {
                dataScanner.stopScanning()
                finish(.success(["text": text, "kind": code.observation.symbology.rawValue]))
                return
            }
        }
    }

    private func finish(_ result: NativeResult) {
        shown?.dismiss(animated: true)
        answer?(result)
        answer = nil
    }
}
