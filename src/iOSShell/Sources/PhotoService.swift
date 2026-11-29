//
//  PhotoService.swift - a photo: { jpeg (base64), width, height, type }
//
//  The camera when the device has one (else the photo library), scaled to 1280 pixels on its long side and sent as
//  JPEG, as web.js does in a browser: one event carries at most 1 MB to the FB app.
//  Info.plist: NSCameraUsageDescription (and NSPhotoLibraryUsageDescription on a device without a camera).
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import UIKit

final class PhotoService: NSObject, UIImagePickerControllerDelegate, UINavigationControllerDelegate {
    static let longSide: CGFloat = 1280
    private var answer: ((NativeResult) -> Void)?

    func request(from presenter: UIViewController?, _ answer: @escaping (NativeResult) -> Void) {
        guard let presenter = presenter, self.answer == nil else {
            answer(.failure("The camera is busy."))
            return
        }
        self.answer = answer
        let picker = UIImagePickerController()
        picker.sourceType = UIImagePickerController.isSourceTypeAvailable(.camera) ? .camera : .photoLibrary
        picker.delegate = self
        presenter.present(picker, animated: true)
    }

    func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {
        picker.dismiss(animated: true)
        guard let image = info[.originalImage] as? UIImage, let scaled = Self.scaled(image),
              let jpeg = scaled.jpegData(compressionQuality: 0.8) else {
            finish(.failure("The photo could not be read."))
            return
        }
        finish(.success(["jpeg": jpeg.base64EncodedString(), "width": Int(scaled.size.width), "height": Int(scaled.size.height),
                         "type": "image/jpeg"]))
    }

    func imagePickerControllerDidCancel(_ picker: UIImagePickerController) {
        picker.dismiss(animated: true)
        finish(.failure("No photo was taken."))
    }

    private func finish(_ result: NativeResult) {
        answer?(result)
        answer = nil
    }

    // no larger than longSide on its long side, drawn at one pixel per point
    private static func scaled(_ image: UIImage) -> UIImage? {
        let scale = min(1, longSide / max(image.size.width, image.size.height))
        let size = CGSize(width: (image.size.width * scale).rounded(), height: (image.size.height * scale).rounded())
        let format = UIGraphicsImageRendererFormat()
        format.scale = 1
        return UIGraphicsImageRenderer(size: size, format: format).image { _ in image.draw(in: CGRect(origin: .zero, size: size)) }
    }
}
