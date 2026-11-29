//
//  LocationService.swift - where the phone is: { latitude, longitude, accuracy (metres) }
//
//  Asks "while using the app" the first time (Info.plist: NSLocationWhenInUseUsageDescription), then takes one reading.
//
//  MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
//

import CoreLocation

final class LocationService: NSObject, CLLocationManagerDelegate {
    private let manager = CLLocationManager()
    private var waiting: [(NativeResult) -> Void] = []

    override init() {
        super.init()
        manager.delegate = self
        manager.desiredAccuracy = kCLLocationAccuracyBest
    }

    func request(_ answer: @escaping (NativeResult) -> Void) {
        waiting.append(answer)
        switch manager.authorizationStatus {
        case .notDetermined: manager.requestWhenInUseAuthorization()    // the reading follows the user's answer
        case .denied, .restricted: finish(.failure("The location was not allowed."))
        default: manager.requestLocation()
        }
    }

    func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        guard !waiting.isEmpty else { return }
        switch manager.authorizationStatus {
        case .notDetermined: break
        case .denied, .restricted: finish(.failure("The location was not allowed."))
        default: manager.requestLocation()
        }
    }

    func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard let place = locations.last else { return }
        finish(.success(["latitude": place.coordinate.latitude, "longitude": place.coordinate.longitude,
                         "accuracy": place.horizontalAccuracy]))
    }

    func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {
        finish(.failure("The location could not be found."))
    }

    private func finish(_ result: NativeResult) {
        let answers = waiting
        waiting.removeAll()
        answers.forEach { $0(result) }
    }
}
