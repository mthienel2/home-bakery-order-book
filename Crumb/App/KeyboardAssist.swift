import UIKit

/// App-wide keyboard behavior, set up once at launch so every screen and sheet gets it:
/// - (The keypad Done button is SwiftUI's keyboard toolbar: NumberBox and .keypadDone().)
/// - Tapping a number field selects what's there, so typing replaces it instead of appending.
/// - Tapping anywhere outside a text field closes the keyboard. Taps still reach buttons and rows.
/// SwiftUI text fields are UITextFields underneath, which is what makes a global hook possible.
@MainActor
final class KeyboardAssist: NSObject, UIGestureRecognizerDelegate {
    static let shared = KeyboardAssist()
    private static let tapName = "crumb.dismissKeyboard"
    private var started = false

    func start() {
        guard !started else { return }
        started = true
        let center = NotificationCenter.default
        center.addObserver(self, selector: #selector(textFieldDidBegin(_:)), name: UITextField.textDidBeginEditingNotification, object: nil)
        center.addObserver(self, selector: #selector(windowDidBecomeKey(_:)), name: UIWindow.didBecomeKeyNotification, object: nil)
    }

    // MARK: Select-all

    private static let keypads: Set<UIKeyboardType> = [.decimalPad, .numberPad, .asciiCapableNumberPad, .phonePad, .numbersAndPunctuation]

    @objc private func textFieldDidBegin(_ note: Notification) {
        guard let field = note.object as? UITextField, Self.keypads.contains(field.keyboardType) else { return }
        if field.keyboardType != .phonePad, !(field.text ?? "").isEmpty {
            DispatchQueue.main.async { field.selectAll(nil) }
        }
    }

    // MARK: Tap outside to dismiss

    @objc private func windowDidBecomeKey(_ note: Notification) {
        guard let window = note.object as? UIWindow,
              !(window.gestureRecognizers ?? []).contains(where: { $0.name == Self.tapName }) else { return }
        let tap = UITapGestureRecognizer(target: self, action: #selector(handleTap(_:)))
        tap.name = Self.tapName
        tap.cancelsTouchesInView = false
        tap.delaysTouchesBegan = false
        tap.delaysTouchesEnded = false
        tap.delegate = self
        window.addGestureRecognizer(tap)
    }

    @objc private func handleTap(_ tap: UITapGestureRecognizer) {
        // Only the field that was being edited when the tap landed gets closed, and only after the tap has
        // reached the button under it. On iPad a form sheet slides back down when the keyboard closes;
        // closing it at once moved the button out from under the finger and the tap was lost. Closing just
        // that field also leaves alone a field the tap's button focused on a new screen.
        guard let editing = Self.currentFirstResponder() else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.05) {
            if editing.isFirstResponder { editing.resignFirstResponder() }
        }
    }

    private static weak var found: UIResponder?
    private static func currentFirstResponder() -> UIResponder? {
        found = nil
        UIApplication.shared.sendAction(#selector(UIResponder.crumbReportFirstResponder), to: nil, from: nil, for: nil)
        return found
    }
    fileprivate static func report(_ responder: UIResponder) { found = responder }

    func gestureRecognizer(_ g: UIGestureRecognizer, shouldReceive touch: UITouch) -> Bool {
        // Let taps on a text field or text view through untouched, so moving between fields works.
        var view = touch.view
        while let v = view {
            if v is UITextField || v is UITextView { return false }
            view = v.superview
        }
        return true
    }

    func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith other: UIGestureRecognizer) -> Bool {
        true
    }
}

private extension UIResponder {
    /// Sent to nil, this reaches the first responder, which reports itself.
    @objc func crumbReportFirstResponder() { KeyboardAssist.report(self) }
}
